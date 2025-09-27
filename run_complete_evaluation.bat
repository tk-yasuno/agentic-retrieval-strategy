@echo off
REM 全フェーズ統合実行スクリプト

echo 🌟 RAG評価システム - 全フェーズ実行
echo =========================================
echo.

REM 仮想環境のPythonを使用
set PYTHON_PATH=%~dp0.venv\Scripts\python.exe

echo 📋 実行オプションを選択してください:
echo  1. Phase 1: Traditional RAG + Agent評価
echo  2. Phase 2: 簡単なAgentic RAG  
echo  3. Phase 3: 高度なAgentic RAG
echo  4. 全フェーズ順次実行
echo  5. Phase 2 + Phase 3 比較実行
echo.

set /p choice="選択 (1-5): "

if "%choice%"=="1" goto phase1
if "%choice%"=="2" goto phase2  
if "%choice%"=="3" goto phase3
if "%choice%"=="4" goto allphases
if "%choice%"=="5" goto comparison

echo 無効な選択です。
pause
exit

:phase1
echo 🎯 Phase 1実行中...
cd rag_benchmark
%PYTHON_PATH% run_rag_eval.py
cd ..\agent_eval  
%PYTHON_PATH% run_agent_eval.py
cd ..
goto end

:phase2
echo 🤖 Phase 2実行中...
%PYTHON_PATH% agentic_rag_standalone.py
goto end

:phase3
echo 🚀 Phase 3実行中...
%PYTHON_PATH% phase3_agentic_rag.py
goto end

:allphases
echo 🌟 全フェーズ順次実行中...
echo.
echo ---- Phase 1: Traditional RAG ----
cd rag_benchmark
%PYTHON_PATH% run_rag_eval.py
cd ..\agent_eval
%PYTHON_PATH% run_agent_eval.py
cd ..
echo.
echo ---- Phase 2: 簡単なAgentic RAG ----
%PYTHON_PATH% agentic_rag_standalone.py
echo.
echo ---- Phase 3: 高度なAgentic RAG ----
%PYTHON_PATH% phase3_agentic_rag.py
goto end

:comparison
echo 🔄 Phase 2 vs Phase 3 比較実行中...
echo.
echo ---- Phase 2実行 ----
%PYTHON_PATH% agentic_rag_standalone.py
echo.
echo ---- Phase 3実行 ----  
%PYTHON_PATH% phase3_agentic_rag.py
echo.
echo 📊 比較分析は各評価結果フォルダをご確認ください
goto end

:end
echo.
echo ✅ 実行完了！
echo.
echo 📁 結果確認:
echo  - eval/ : Phase 1結果
echo  - agentic_eval/ : Phase 2結果
echo  - phase3_eval/ : Phase 3結果
echo.
pause