# run.ps1 - 前台运行 trae2api 实例 B（由 start.ps1 独立拉起，不随终端会话退出）
$root = $PSScriptRoot
if (-not $root) { $root = Split-Path -Parent $MyInvocation.MyCommand.Definition }
Set-Location $root
$logDir = Join-Path $root 'logs'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null

$envFile = Join-Path $root '.env'
if (Test-Path $envFile) {
    foreach ($line in (Get-Content $envFile -Encoding UTF8)) {
        $line = $line.Trim().TrimStart([char]0xFEFF)
        if ($line -eq '' -or $line.StartsWith('#')) { continue }
        $i = $line.IndexOf('=')
        if ($i -lt 1) { continue }
        [Environment]::SetEnvironmentVariable($line.Substring(0, $i).Trim(), $line.Substring($i + 1).Trim(), 'Process')
    }
}

# 端口已在监听说明实例已在运行（例如开机任务与登录任务同时触发），直接退出避免重复启动
$cfg = Get-Content (Join-Path $root 'config.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$port = [int]($cfg.listen -replace '.*:', '')
if (Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue) {
    "port $port already listening, skip" | Out-File (Join-Path $logDir 'boot.log') -Encoding utf8 -Append
    exit 0
}

$exe = Join-Path (Split-Path -Parent $root) 'trae2api\trae2api.exe'
Start-Process -FilePath $exe `
    -ArgumentList '-config', (Join-Path $root 'config.json') `
    -WorkingDirectory $root `
    -WindowStyle Hidden `
    -RedirectStandardOutput (Join-Path $logDir 'stdout.log') `
    -RedirectStandardError (Join-Path $logDir 'stderr.log') `
    -Wait
