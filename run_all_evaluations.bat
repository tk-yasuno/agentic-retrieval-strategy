@echo off
REM RAGベンチマーク実行スクリプト (Windows)
REM 仮想環境を使用

echo 🚀 RAGベンチマーク評価を開始します...

REM 仮想環境のPythonを使用
set PYTHON_PATH=%~dp0.venv\Scripts\python.exe

REM RAGベンチマーク実行
cd rag_benchmark
%PYTHON_PATH% run_rag_eval.py

echo ✅ RAGベンチマーク完了

REM エージェント評価実行
cd ..\agent_eval
echo 🤖 エージェント評価を開始します...
%PYTHON_PATH% run_agent_eval.py

echo ✅ 全評価完了！結果をご確認ください。
pause