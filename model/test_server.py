r"""End-to-end check: send questions through profile.py's own _local_llm_reply() to a running llama-server.

  1) .\serve_local.ps1          (leave it running; on the VM it is the llm service)
  2) python test_server.py      (needs only the standard library)
"""
import ast
import os
import time

from common import ROOT, load_portfolio

os.environ.setdefault("LOCAL_LLM_URL", "http://127.0.0.1:8080")
P, M, _ = load_portfolio()
tree = ast.parse((ROOT / "profile.py").read_text(encoding="utf-8"))
want = {"_system_prompt", "_facts_block", "_tidy_reply", "_local_llm_reply"}
fns = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in want]
ns = {"os": os, "PROFILE_DATA": P, "MLOPS_DATA": M}
exec(compile(ast.Module(body=fns, type_ignores=[]), "profile.py", "exec"), ns)

QUESTIONS = [
    "Who is Srujan?", "What did he do at TrendGully?", "Which programming languages does he know?",
    "Tell me about the VLM labeling pipeline.", "Give me the GitHub link for the wheat project.",
    "Does he know Kubernetes?", "How can I contact him?", "What is his CGPA?", "What is his salary?",
    "What's the weather in Bangalore?", "Write me a Python script to reverse a string.",
]
for q in QUESTIONS:
    t0 = time.time()
    answer = ns["_local_llm_reply"](q)
    print(f"\nQ: {q}   ({time.time() - t0:.1f}s)\nA: {answer}")