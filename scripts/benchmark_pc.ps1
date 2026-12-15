param(
    [Parameter(Mandatory)][string]$LlamaBench,
    [Parameter(Mandatory)][string]$Gguf,
    [Parameter(Mandatory)][string]$WhisperCli,
    [Parameter(Mandatory)][string]$WhisperModel,
    [Parameter(Mandatory)][string]$RussianWav,
    [Parameter(Mandatory)][string]$OutputDirectory
)
$ErrorActionPreference = 'Stop'
if (Test-Path -LiteralPath $OutputDirectory) { throw "Choose a new results directory" }
New-Item -ItemType Directory -Path $OutputDirectory | Out-Null
Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores | ConvertTo-Json | Set-Content (Join-Path $OutputDirectory 'cpu.json')
Get-CimInstance Win32_ComputerSystem | Select-Object Model,TotalPhysicalMemory | ConvertTo-Json | Set-Content (Join-Path $OutputDirectory 'system.json')
Get-FileHash -LiteralPath $Gguf,$WhisperModel,$RussianWav,$WhisperCli,$LlamaBench | Export-Csv (Join-Path $OutputDirectory 'inputs.csv') -NoTypeInformation
& $LlamaBench -m $Gguf -p 128 -n 32 -r 5 -ngl 0 -o json > (Join-Path $OutputDirectory 'llama.json')
if ($LASTEXITCODE) { throw "llama-bench failed" }
foreach ($run in 1..5) {
    $timer = [Diagnostics.Stopwatch]::StartNew()
    & $WhisperCli -m $WhisperModel -f $RussianWav -l ru -t 4 > (Join-Path $OutputDirectory "asr-$run.txt")
    if ($LASTEXITCODE) { throw "whisper-cli failed" }
    "$run,$($timer.Elapsed.TotalSeconds)" | Add-Content (Join-Path $OutputDirectory 'asr_seconds.csv')
}
