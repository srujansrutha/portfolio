# One-time: create model\.venv and install PyTorch (CUDA 12.8, needed by RTX 50-series) plus training libraries.
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $here
if (-not (Test-Path ".venv")) { py -3.13 -m venv .venv }
$py = Join-Path $here ".venv\Scripts\python.exe"
& $py -m pip install --upgrade pip
& $py -m pip install torch --index-url https://download.pytorch.org/whl/cu128
& $py -m pip install -r requirements-train.txt
& $py -c "import torch; print('torch', torch.__version__, '| cuda', torch.cuda.is_available(), '|', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'no GPU')"
Write-Host "SETUP DONE"