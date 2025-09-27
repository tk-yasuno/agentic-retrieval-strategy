#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Phase 2: 簡単なAgentic RAG実行スクリプト
"""

import os
import sys

# パス設定
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

# メイン実行
if __name__ == "__main__":
    print("🚀 Phase 2: 簡単なAgentic RAG評価開始")
    
    try:
        from agentic_rag_concept import AgenticRAGSystem
        agentic_system = AgenticRAGSystem()
        agentic_system.run_agentic_evaluation()
    except Exception as e:
        print(f"❌ エラー: {str(e)}")
        print("\n📋 前提条件確認:")
        print("1. Ollamaが起動していますか？")
        print("2. mistral, phi4モデルがpull済みですか？") 
        print("3. 仮想環境がアクティベートされていますか？")
        print("\n🔧 解決策:")
        print("1. ollama serve")
        print("2. ollama list でモデル確認")
        print("3. activate_venv.bat")
        
        import traceback
        traceback.print_exc()