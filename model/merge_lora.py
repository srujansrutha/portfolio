"""Fold the LoRA adapter into the base model -> out/merged (a normal Hugging Face model folder)."""
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

from common import BASE_MODEL, OUT

tok = AutoTokenizer.from_pretrained(str(OUT / "lora"))
base = AutoModelForCausalLM.from_pretrained(BASE_MODEL, torch_dtype=torch.bfloat16)
model = PeftModel.from_pretrained(base, str(OUT / "lora")).merge_and_unload()
model.save_pretrained(str(OUT / "merged"), safe_serialization=True)
tok.save_pretrained(str(OUT / "merged"))
print("merged model saved to", OUT / "merged")