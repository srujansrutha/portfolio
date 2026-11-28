# Convert out\merged to GGUF and shrink it to Q4_K_M (about 400 MB) -> out\portfolio-q4_k_m.gguf
# Downloads a pinned llama.cpp build (conversion script + Windows binaries) into model\tools on first run.
# The same build is used on the VM (vm_setup.sh), so both sides agree. Override with $env:LLAMA_TAG = "bNNNN".
$ErrorActionPreference = "Stop"
$tag   = if ($env:LLAMA_TAG) { $env:LLAMA_TAG } else { "b12823" }
$here  = Split-Path -Parent $MyInvocation.MyCommand.Path
$py    = Join-Path $here ".venv\Scripts\python.exe"
$tools = Join-Path $here "tools"
$out   = Join-Path $here "out"
New-Item -ItemType Directory -Force $tools | Out-Null
if (-not (Test-Path (Join-Path $out "merged"))) { throw "Run merge_lora.py first (out\merged is missing)." }

$src = Join-Path $tools "llama.cpp"
if (-not (Test-Path $src)) { git clone --depth 1 --branch $tag https://github.com/ggml-org/llama.cpp $src }

$bin = Join-Path $tools "llama-bin"
$quant = Get-ChildItem $bin -Recurse -Filter llama-quantize.exe -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $quant) {
    $zip = Join-Path $tools "llama-bin.zip"
    Invoke-WebRequest "https://github.com/ggml-org/llama.cpp/releases/download/$tag/llama-$tag-bin-win-cpu-x64.zip" -OutFile $zip
    Expand-Archive $zip -DestinationPath $bin -Force
    $quant = Get-ChildItem $bin -Recurse -Filter llama-quantize.exe | Select-Object -First 1
}
if (-not $quant) { throw "llama-quantize.exe not found under $bin" }

$f16 = Join-Path $out "portfolio-f16.gguf"
$q4  = Join-Path $out "portfolio-q4_k_m.gguf"
& $py (Join-Path $src "convert_hf_to_gguf.py") (Join-Path $out "merged") --outfile $f16 --outtype f16
& $quant.FullName $f16 $q4 Q4_K_M
"{0}: {1:N0} MB" -f $q4, ((Get-Item $q4).Length / 1MB)