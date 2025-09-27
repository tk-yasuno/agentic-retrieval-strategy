@echo off
REM 仮想環境アクティベートスクリプト

echo 🔧 Python仮想環境をアクティベートします...
call .venv\Scripts\activate.bat

echo ✅ 仮想環境がアクティベートされました
echo 📊 Python環境情報:
python --version
echo 📦 インストール済みパッケージ:
pip list --format=columns

echo.
echo 💡 使用方法:
echo   - RAGベンチマーク実行: cd rag_benchmark && python run_rag_eval.py
echo   - エージェント評価実行: cd agent_eval && python run_agent_eval.py  
echo   - 全評価実行: run_all_evaluations.bat
echo.
echo 🚪 仮想環境を終了するには: deactivate
echo.