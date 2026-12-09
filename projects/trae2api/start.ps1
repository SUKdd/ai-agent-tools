# start.ps1 - 通过 WMI 独立启动 trae2api 实例 A（不随当前终端会话退出）
$root = $PSScriptRoot
if (-not $root) { $root = Split-Path -Parent $MyInvocation.MyCommand.Definition }

$cfg = Join-Path $root 'config.json'
Get-CimInstance Win32_Process -Filter "Name='trae2api.exe'" -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*$cfg*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }

$runScript = Join-Path $root 'run.ps1'
if (-not (Test-Path $runScript)) { "missing $runScript"; exit 1 }

$cmd = 'powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "' + $runScript + '"'
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{
    CommandLine      = $cmd
    CurrentDirectory = $root
}
if ($r.ReturnValue -ne 0) {
    "start failed, ReturnValue=$($r.ReturnValue)"
    exit 1
}
"instance A started (WMI PID=$($r.ProcessId)), listen :7870, admin http://127.0.0.1:7870/admin"
