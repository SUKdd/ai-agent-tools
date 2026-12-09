# 一键启动：重启 Edge（带 CDP 调试端口）并启动刷课监控
# 前置: 先运行 setup.ps1 生成 config.json 并填入课程 URL
# 用法: powershell -ExecutionPolicy Bypass -File start.ps1

$ErrorActionPreference = 'Stop'
$scriptDir = $PSScriptRoot
$configPath = Join-Path $scriptDir 'config.json'

if (-not (Test-Path $configPath)) {
    Write-Host '!! 未找到 config.json，请先运行 setup.ps1 生成并填写' -ForegroundColor Red
    exit 1
}
$cfg = Get-Content $configPath -Raw | ConvertFrom-Json

$EdgePath = $cfg.edgePath
$UserData = $cfg.userDataDir
$CourseUrl = $cfg.courseUrl
$Workdir = $cfg.workdir
$Junction = Join-Path $Workdir 'edge_junction'

if (-not $CourseUrl) {
    Write-Host '!! config.json 中 courseUrl 为空，请填写你的课程播放页 URL' -ForegroundColor Red
    exit 1
}
if (-not (Test-Path $EdgePath)) {
    Write-Host "!! 找不到 Edge: $EdgePath，请修改 config.json" -ForegroundColor Red
    exit 1
}
New-Item -ItemType Directory -Force -Path $Workdir | Out-Null

Write-Host '== 关闭现有 Edge（保留登录态）=='
Get-Process msedge -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 3

Write-Host '== 创建 profile junction（默认配置必须用 junction 才能开调试端口）=='
if (-not (Test-Path $Junction)) {
    New-Item -ItemType Junction -Path $Junction -Target $UserData | Out-Null
}

Write-Host "== 启动 Edge (port $($cfg.port)) =="
Start-Process $EdgePath -ArgumentList "--remote-debugging-port=$($cfg.port)","--remote-allow-origins=*","--user-data-dir=$Junction","--restore-last-session",$CourseUrl
Start-Sleep -Seconds 8

$ok = $false
for ($i = 0; $i -lt 10; $i++) {
    try {
        $null = Invoke-WebRequest -Uri "http://127.0.0.1:$($cfg.port)/json/version" -UseBasicParsing -TimeoutSec 3
        $ok = $true
        break
    } catch {
        Start-Sleep -Seconds 2
    }
}
if (-not $ok) {
    Write-Host "!! 调试端口 $($cfg.port) 未就绪，请检查 Edge" -ForegroundColor Red
    exit 1
}
Write-Host '== Edge 调试端口就绪 =='

Write-Host '== 启动刷课监控 watch.mjs（后台）=='
Remove-Item (Join-Path $Workdir 'watcher.log') -ErrorAction SilentlyContinue
Start-Process node -ArgumentList (Join-Path $scriptDir 'watch.mjs') -RedirectStandardOutput (Join-Path $Workdir 'stdout.log') -RedirectStandardError (Join-Path $Workdir 'stderr.log') -WindowStyle Hidden
Start-Sleep -Seconds 12
$logFile = Join-Path $Workdir 'watcher.log'
if (Test-Path $logFile) {
    Write-Host '== 监控已启动，最新日志: =='
    Get-Content $logFile | Select-Object -Last 10
} else {
    Write-Host '!! watcher.log 未生成，检查 stderr.log' -ForegroundColor Red
    Get-Content (Join-Path $Workdir 'stderr.log') -ErrorAction SilentlyContinue | Select-Object -Last 10
}
