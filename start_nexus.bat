@echo off
title Nexus AI
cd /d "D:\AI_Chatbot"

ollama list >nul 2>&1

if errorlevel 1 (
    start "" /min ollama serve
    timeout /t 5 /nobreak >nul
)

"D:\AI_Chatbot\venv\Scripts\python.exe" "D:\AI_Chatbot\desktop.py"

if errorlevel 1 pause