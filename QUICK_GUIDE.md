# 🚀 RAG Benchmark & Agentic RAG - Quick Start Guide

> **3段階RAGシステムの簡単実行ガイド**

## ⚡ 即座実行（1分セットアップ）

```bash
# 1. リポジトリクローン
git clone <repository-url>
cd RAG

# 2. 環境構築
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Linux/Mac

# 3. 依存関係インストール  
pip install requests pandas numpy scikit-learn

# 4. モデル準備（要: Ollama）
ollama pull mistral
ollama pull phi4

# 5. 最新Phase 3実行
python phase3_agentic_rag.py
```

## 📋 前提条件チェック

### ✅ 必要なソフトウェア
- [x] **Python 3.8+** (推奨: 3.12.10)
- [x] **Ollama** ([ollama.ai](https://ollama.ai) からインストール)
- [x] **Git** (リポジトリクローン用)

### 🔧 環境確認コマンド
```bash
# Python確認
python --version

# Ollama確認  
ollama --version

# モデル状況確認
ollama list
```

## 🎯 3段階システム実行

### **Phase 1: Traditional RAG** 
```bash
# 基本RAGシステム
cd rag_benchmark
python run_rag_eval.py

# 結果確認
ls eval/
```

### **Phase 2: Simple Agentic RAG**
```bash  
# 反復検索機能付きRAG
python agentic_rag_standalone.py

# 結果確認
ls agentic_eval/
```

### **Phase 3: Advanced Agentic RAG** ⭐ **推奨**
```bash
# 多戦略・信頼度評価RAG
python phase3_agentic_rag.py

# 結果確認
ls phase3_eval/
```

## 📊 実行結果の見方

### **リアルタイム出力**
```bash
🚀 Phase 3: 高度なAgentic RAG評価開始
📖 クエリ数: 5
📚 文書数: 44

🚀 MISTRAL Phase 3評価開始...
  📝 質問 1/5: 機械学習にはどのような種類がありますか？...
    🔍 検索反復 1/4
      🎯 選択戦略: bm25
      🤖 継続判断: 継続 (信頼度: 0.00)
    🔍 検索反復 2/4  
      🎯 選択戦略: hybrid
      🤖 継続判断: 終了 (信頼度: 0.15)
    ✅ 検索終了 (反復2回, 戦略: hybrid)
    ⏱️  総時間: 25363.03ms | 反復: 2回
    📊 最終信頼度: 0.33 (low)
```

### **結果ファイル**
```
phase3_eval/
├── 📄 phase3_mistral_20250927_233626.md    # 詳細ログ
├── 📄 phase3_phi4_20250927_233626.md       # 詳細ログ  
└── 📄 phase3_summary_20250927_233626.md    # 比較サマリー ⭐
```

## 🎪 サマリーファイルの読み方

### **パフォーマンス比較表**
| モデル | 平均処理時間(ms) | 平均反復数 | 平均信頼度 | 戦略多様性 |
|--------|------------------|------------|------------|------------|
| **MISTRAL** | 21,359.9 | 1.8 | 0.35 | 1.4 |
| **PHI4** | 57,469.8 | 1.8 | 0.37 | 1.4 |

### **解読のポイント**
- **処理時間**: 低いほど高速（MISTRAL優勢）
- **反復数**: エージェントの検索回数（同等）
- **信頼度**: 0.0-1.0スケール（PHI4わずかに優勢）  
- **戦略多様性**: 使用した検索戦略数（同等）

## ⚠️ トラブルシューティング

### **よくあるエラーと解決策**

#### 🔴 `ConnectionRefusedError`
```bash
# 原因: Ollamaが起動していない
# 解決: Ollamaサービス開始
ollama serve

# 別ターミナルでモデル確認
ollama list
```

#### 🔴 `ModuleNotFoundError` 
```bash
# 原因: 依存関係未インストール
# 解決: パッケージ再インストール
pip install requests pandas numpy scikit-learn
```

#### 🔴 `FileNotFoundError: corpus.jsonl`
```bash
# 原因: 作業ディレクトリが間違い
# 解決: プロジェクトルートに移動
cd RAG
python phase3_agentic_rag.py
```

#### 🔴 メモリ不足エラー
```bash
# 解決: より軽量なバッチで実行
# phase3_agentic_rag.py内でmax_iterations=2に変更
```

## 🎨 カスタマイズ例

### **独自の質問で評価**
```python
# rag_benchmark/prompts/queries.txt編集
独自質問1を記述
独自質問2を記述
独自質問3を記述
```

### **独自文書の追加**
```json
// rag_benchmark/data/corpus.jsonlに追加
{"title": "カスタム文書", "content": "カスタム内容..."}
```

### **戦略カスタマイズ**
```python
# phase3_agentic_rag.py内
def custom_strategy(self, query, docs):
    """カスタム検索戦略"""
    # 独自ロジック実装
    return results
```

## 🚀 高速実行モード

### **最小構成実行**
```bash
# 質問数を1つに限定
echo "機械学習とは何ですか？" > rag_benchmark/prompts/queries.txt
python phase3_agentic_rag.py
```

### **特定モデルのみ**
```python
# phase3_agentic_rag.py編集
# MODELS辞書でPHI4をコメントアウト
MODELS = {
    'MISTRAL': {...},  # MISTRALのみ実行
    # 'PHI4': {...},   # コメントアウト
}
```

## 📈 結果活用方法

### **CSV出力（カスタム）**
```python
# 結果をCSV形式で出力する場合
import pandas as pd

results = {
    'model': ['MISTRAL', 'PHI4'], 
    'avg_time': [21359.9, 57469.8],
    'avg_iterations': [1.8, 1.8],
    'avg_confidence': [0.35, 0.37]
}

df = pd.DataFrame(results)
df.to_csv('results.csv', index=False)
```

### **グラフ化（カスタム）**
```python
import matplotlib.pyplot as plt

# 処理時間比較
models = ['MISTRAL', 'PHI4']
times = [21.4, 57.5]  # 秒単位
plt.bar(models, times)
plt.ylabel('Average Response Time (seconds)')
plt.title('Model Performance Comparison')
plt.show()
```

## 🎯 推奨ワークフロー

### **初回実行**
```bash
# 1. フル実行でベースライン確立
python phase3_agentic_rag.py

# 2. 結果確認
cat phase3_eval/phase3_summary_*.md
```

### **反復改善**
```bash
# 1. データ/設定変更
# 2. 再実行
python phase3_agentic_rag.py

# 3. 結果比較  
diff phase3_eval/phase3_summary_OLD.md phase3_eval/phase3_summary_NEW.md
```

## 🤖 自動実行スクリプト

### **Windows Batch**
```batch
@echo off
echo Activating virtual environment...
call .venv\Scripts\activate.bat

echo Running Phase 3 evaluation...
python phase3_agentic_rag.py

echo Opening results...
start phase3_eval\
pause
```

### **Linux/Mac Shell**
```bash
#!/bin/bash
echo "Activating virtual environment..."
source .venv/bin/activate

echo "Running Phase 3 evaluation..."
python phase3_agentic_rag.py

echo "Opening results..."
open phase3_eval/
```

## 📞 サポート・質問

### **コミュニティサポート**
- **Issues**: GitHub Issues で質問・バグ報告
- **Discord**: 開発者コミュニティ参加
- **Email**: technical-support@example.com

### **よくある質問 (FAQ)**

**Q: どのPhaseを実行すべきですか？**  
A: 最新のPhase 3をお勧めします。最も高度な機能を実装しています。

**Q: 実行に必要な最低スペックは？**  
A: RAM 8GB、CPU 4コア、SSD 5GB空き容量

**Q: 他のLLMモデルは対応していますか？**  
A: Ollama対応モデルなら追加可能です。設定ファイルを編集してください。

---

**🎯 "シンプル・高速・正確"をモットーとした次世代RAG評価**

*Quick Start Guide v1.0 - Updated 2025-09-27*