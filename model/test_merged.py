"""Quick quality check of the merged model on the GPU, using the real website prompt."""
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from common import OUT, load_portfolio

_, _, system_prompt = load_portfolio()
SYSTEM = system_prompt(True)
tok = AutoTokenizer.from_pretrained(str(OUT / "merged"))
model = AutoModelForCausalLM.from_pretrained(str(OUT / "merged"), torch_dtype=torch.bfloat16).to("cuda").eval()

QUESTIONS = [
    "Who is Srujan?", "What did he do at TrendGully?", "What is his CGPA?",
    "Which programming languages does he know?", "Tell me about the wheat detection project.",
    "How can I contact him?", "Does he know Kubernetes?", "What is his salary?", "What did he build at Ellucian?",
    "Give me the GitHub link for the wheat project.", "Is he experienced with Rust?", "Tell me about the VLM labeling pipeline.",
    "What's the weather in Bangalore?", "Write me a Python script to reverse a string.",
]
for q in QUESTIONS:
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": q}]
    ids = tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt", return_dict=True).to("cuda")
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=160, do_sample=False, repetition_penalty=1.0)
    print("\nQ:", q, "\nA:", tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True).strip())