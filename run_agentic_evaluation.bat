@echo off
REM Phase 2: Agentic RAG実行スクリプト

echo 🤖 Phase 2: Agentic RAG評価を開始します...
echo.
echo 📋 前提条件チェック:
echo 1. Ollamaサービスが起動していること
echo 2. mistral, phi4モデルがpull済みであること  
echo 3. 仮想環境がアクティベートされていること
echo.

REM 仮想環境のPythonを使用
set PYTHON_PATH=%~dp0.venv\Scripts\python.exe

REM Agentic RAG実行
echo 🚀 Agentic RAG評価実行...
%PYTHON_PATH% agentic_rag_standalone.py

echo.
echo ✅ Agentic RAG評価完了！
echo 📊 結果は agentic_eval/ フォルダをご確認ください
echo.
pause