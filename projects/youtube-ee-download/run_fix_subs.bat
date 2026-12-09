@echo off
chcp 65001 >nul
set HTTP_PROXY=http://127.0.0.1:7897
set HTTPS_PROXY=http://127.0.0.1:7897
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1
rem 使用小牛自带 Python（有 faster_whisper / torch）
set PY=D:\Download\小牛视频翻译GPU版本CUDA129\tools\py\python.exe
set SCRIPT=C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\youtube_ee_download\fix_bilingual_subs.py
"%PY%" "%SCRIPT%"
echo SUBFIX_DONE rc=%errorlevel%
pause
