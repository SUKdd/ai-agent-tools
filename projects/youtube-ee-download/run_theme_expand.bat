@echo off
chcp 65001 >nul
set HTTP_PROXY=http://127.0.0.1:7897
set HTTPS_PROXY=http://127.0.0.1:7897
set ALL_PROXY=http://127.0.0.1:7897
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1
set PY=C:\Users\SKDD.I5-14600KF-SKDD\AppData\Local\Programs\Python\Python38\python.exe
"%PY%" "C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\youtube_ee_download\download_theme_expand.py"
echo THEME_DONE
