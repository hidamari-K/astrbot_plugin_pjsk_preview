@echo off
chcp 65001 >nul
cd /d D:\qqbot\mmw
"D:\qqbot\AstrBot\.venv\Scripts\python.exe" pack_server.py >> "D:\qqbot\logs\pack.log" 2>&1
