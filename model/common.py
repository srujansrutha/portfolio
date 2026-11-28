"""Shared helpers: paths, base model name, and a loader for the portfolio data + chat prompt."""
import ast
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                 # the portfolio repo (holds profile.py)
OUT = HERE / "out"                 # trained adapter, merged model, GGUF (git-ignored)
DATA = HERE / "data"               # generated training data (git-ignored)

# Small, ungated, Apache-2.0 chat model. Override with:  $env:BASE_MODEL = "google/gemma-3-270m-it"
BASE_MODEL = os.environ.get("BASE_MODEL", "Qwen/Qwen2.5-0.5B-Instruct")


def load_portfolio():
    """Read PROFILE_DATA, MLOPS_DATA, _system_prompt() and _facts_block() out of profile.py WITHOUT
    importing the web app (so FastAPI is not needed here).
    Returns (profile, mlops, system_prompt); call system_prompt(True) for the detailed local-model prompt."""
    tree = ast.parse((ROOT / "profile.py").read_text(encoding="utf-8"))
    data, fns = {}, []
    for node in tree.body:
        if (isinstance(node, ast.Assign) and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name)
                and node.targets[0].id in ("PROFILE_DATA", "MLOPS_DATA")):
            data[node.targets[0].id] = ast.literal_eval(node.value)
        elif isinstance(node, ast.FunctionDef) and node.name in ("_system_prompt", "_facts_block"):
            fns.append(node)
    if len(data) != 2 or len(fns) != 2:
        raise SystemExit("profile.py must define PROFILE_DATA, MLOPS_DATA, _system_prompt() and _facts_block().")
    ns = dict(data)
    exec(compile(ast.Module(body=fns, type_ignores=[]), "profile.py", "exec"), ns)
    return data["PROFILE_DATA"], data["MLOPS_DATA"], ns["_system_prompt"]