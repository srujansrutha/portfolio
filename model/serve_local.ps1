# Run the quantized model on this PC with the same flags the VM uses, then point the site at it:
#   $env:LOCAL_LLM_URL = "http://127.0.0.1:8080"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$srv = Get-ChildItem (Join-Path $here "tools\llama-bin") -Recurse -Filter llama-server.exe | Select-Object -First 1
if (-not $srv) { throw "Run convert_gguf.ps1 first." }
& $srv.FullName -m (Join-Path $here "out\portfolio-q4_k_m.gguf") --host 127.0.0.1 --port 8080 -c 4096 -t 2 -np 1