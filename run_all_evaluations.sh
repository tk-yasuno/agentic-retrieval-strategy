#!/bin/bash
# RAGベンチマーク実行スクリプト

echo "🚀 RAGベンチマーク評価を開始します..."

# RAGベンチマーク実行
cd rag_benchmark
python run_rag_eval.py

echo "✅ RAGベンチマーク完了"

# エージェント評価実行  
cd ../agent_eval
echo "🤖 エージェント評価を開始します..."
python run_agent_eval.py

echo "✅ 全評価完了！結果をご確認ください。"