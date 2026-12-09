# 一键检测本机环境并生成 config.json
# 用法: powershell -ExecutionPolicy Bypass -File setup.ps1
# 生成后请用编辑器打开 config.json，填入你的课程 URL（courseUrl）

$ErrorActionPreference = 'SilentlyContinue'

Write-Host '== 检测 Node.js =='
$node = Get-Command node -ErrorAction SilentlyContinue
if (-not $node) {
    Write-Host '!! 未找到 Node.js，请先安装 (https://nodejs.org) 18 或更高版本' -ForegroundColor Red
    exit 1
}
Write-Host "  node: $($node.Source)"
node --version

Write-Host '== 检测 Edge =='
$candidates = @(
    'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    'C:\Program Files\Microsoft\Edge\Application\msedge.exe'
)
$edge = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $edge) {
    Write-Host '!! 未找到 Edge，请修改 config.json 中的 edgePath' -ForegroundColor Red
}

Write-Host '== 生成 config.json =='
$userDataDir = Join-Path $env:LOCALAPPDATA 'Microsoft\Edge\User Data'
$workdir = Join-Path $env:TEMP 'opencode\xxt_shuake'

$config = @{
    port        = 9222
    edgePath    = $edge
    userDataDir = $userDataDir
    workdir     = $workdir
    courseUrl   = ''
} | ConvertTo-Json

$scriptDir = $PSScriptRoot
$configPath = Join-Path $scriptDir 'config.json'
Set-Content -Path $configPath -Value $config -Encoding UTF8
Write-Host "已生成: $configPath"
Write-Host ''
Write-Host '== 下一步 ==' -ForegroundColor Green
Write-Host '1. 用编辑器打开 config.json，把 courseUrl 填成你的学习通课程播放页 URL（从浏览器地址栏复制）'
Write-Host '2. 用 Edge 登录学习通（保持登录态）'
Write-Host '3. 运行: powershell -ExecutionPolicy Bypass -File start.ps1'
