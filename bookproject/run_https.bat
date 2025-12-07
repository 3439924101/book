@echo off
REM HTTPS 启动脚本（Windows）
python manage.py runsslserver 0.0.0.0:8000 --certificate ssl\cert.pem --key ssl\key.pem
pause













