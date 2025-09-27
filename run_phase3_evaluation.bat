@echo off
REM Phase 3: 高度なAgentic RAG実行スクリプト

echo 🚀 Phase 3: 高度なAgentic RAG評価を開始します...
echo.
echo ✨ Phase 3の新機能:
echo  🎯 検索戦略の多様化 (BM25, Semantic, Hybrid, Targeted)
echo  📊 情報信頼度評価 (一貫性・完全性・関連性)
echo  🔄 動的戦略選択
echo  📈 信頼度ベース継続判断
echo.

REM 仮想環境のPythonを使用
set PYTHON_PATH=%~dp0.venv\Scripts\python.exe

REM Phase 3実行
echo 🔬 Phase 3評価実行中...
%PYTHON_PATH% phase3_agentic_rag.py

echo.
echo ✅ Phase 3評価完了！
echo 📊 結果は phase3_eval/ フォルダをご確認ください
echo.
echo 📈 Phase 2との比較:
echo  - より多様な検索戦略
echo  - 信頼度評価による品質保証  
echo  - 戦略選択の自動最適化
echo.
pause