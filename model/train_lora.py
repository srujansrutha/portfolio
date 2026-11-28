"""LoRA fine-tune a small chat model on data/train.jsonl.   Run:  python train_lora.py"""
import json

import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer, Trainer, TrainingArguments

from common import BASE_MODEL, DATA, OUT

EPOCHS = 2
LR = 2e-4
GRAD_ACCUM = 8
MAX_LEN = 3072

tok = AutoTokenizer.from_pretrained(BASE_MODEL)
if tok.pad_token is None:
    tok.pad_token = tok.eos_token


def encode(messages):
    """Tokenize one chat; only the assistant answer counts toward the loss."""
    prompt = tok.apply_chat_template(messages[:-1], tokenize=False, add_generation_prompt=True)
    full = tok.apply_chat_template(messages, tokenize=False)
    p_ids = tok(prompt, add_special_tokens=False)["input_ids"]
    f_ids = tok(full, add_special_tokens=False)["input_ids"]
    if f_ids[: len(p_ids)] != p_ids or len(f_ids) > MAX_LEN:
        return None
    return {"input_ids": f_ids, "labels": [-100] * len(p_ids) + f_ids[len(p_ids):]}


def load(name):
    lines = (DATA / name).read_text(encoding="utf-8").splitlines()
    rows = [encode(json.loads(l)["messages"]) for l in lines if l.strip()]
    kept = [r for r in rows if r]
    print(f"{name}: kept {len(kept)}/{len(rows)}, longest {max(len(r['input_ids']) for r in kept)} tokens")
    return kept


class Rows(torch.utils.data.Dataset):
    def __init__(self, rows):
        self.rows = rows

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, i):
        return self.rows[i]


def collate(batch):
    n = max(len(b["input_ids"]) for b in batch)
    ids = torch.full((len(batch), n), tok.pad_token_id, dtype=torch.long)
    lab = torch.full((len(batch), n), -100, dtype=torch.long)
    att = torch.zeros((len(batch), n), dtype=torch.long)
    for i, b in enumerate(batch):
        k = len(b["input_ids"])
        ids[i, :k] = torch.tensor(b["input_ids"])
        lab[i, :k] = torch.tensor(b["labels"])
        att[i, :k] = 1
    return {"input_ids": ids, "labels": lab, "attention_mask": att}


train, val = Rows(load("train.jsonl")), Rows(load("val.jsonl"))

model = AutoModelForCausalLM.from_pretrained(BASE_MODEL, torch_dtype=torch.bfloat16)
model = get_peft_model(model, LoraConfig(
    r=16, lora_alpha=32, lora_dropout=0.05, task_type="CAUSAL_LM",
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]))
for prm in model.parameters():          # keep the small LoRA weights in fp32 for stable training
    if prm.requires_grad:
        prm.data = prm.data.float()
model.print_trainable_parameters()

class AnswerOnlyTrainer(Trainer):
    """Scores only the answer tokens. The long prompt would otherwise need a huge (length x vocab) logits
    tensor that does not fit in 8 GB. Needs batch size 1 (which this script uses)."""

    def compute_loss(self, model, inputs, return_outputs=False, num_items_in_batch=None, **kwargs):
        labels = inputs.pop("labels")
        first = int((labels[0] != -100).nonzero()[0])        # index of the first answer token
        keep = labels.shape[1] - first + 1                    # logits for positions first-1 .. end
        out = model(**inputs, logits_to_keep=keep)
        logits = out.logits[:, :-1].float()
        target = labels[:, first:]
        flat_logits, flat_target = logits.reshape(-1, logits.size(-1)), target.reshape(-1)
        if num_items_in_batch is not None:
            loss = torch.nn.functional.cross_entropy(flat_logits, flat_target, ignore_index=-100, reduction="sum")
            loss = loss / num_items_in_batch
        else:
            loss = torch.nn.functional.cross_entropy(flat_logits, flat_target, ignore_index=-100)
        return (loss, out) if return_outputs else loss


args = TrainingArguments(
    output_dir=str(OUT / "trainer"), per_device_train_batch_size=1, per_device_eval_batch_size=1,
    gradient_accumulation_steps=GRAD_ACCUM, num_train_epochs=EPOCHS, learning_rate=LR,
    lr_scheduler_type="cosine", warmup_steps=6, logging_steps=5, save_strategy="no",
    report_to="none", bf16=True, remove_unused_columns=False,
    prediction_loss_only=True, gradient_checkpointing=True, gradient_checkpointing_kwargs={"use_reentrant": False})
trainer = AnswerOnlyTrainer(model=model, args=args, train_dataset=train, eval_dataset=val, data_collator=collate)

print("validation loss before training:", round(trainer.evaluate()["eval_loss"], 4))
trainer.train()
print("validation loss after training: ", round(trainer.evaluate()["eval_loss"], 4))

model.save_pretrained(str(OUT / "lora"))
tok.save_pretrained(str(OUT / "lora"))
print("saved adapter to", OUT / "lora")