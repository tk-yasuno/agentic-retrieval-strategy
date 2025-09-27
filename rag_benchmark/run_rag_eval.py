#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAGベンチマークテンプレート - メイン実行スクリプト
Mistral Small 3.2 と Phi-4 Mini の性能比較評価

実行方法:
    python run_rag_eval.py

出力:
    - eval/latency_log.csv: 応答時間ログ
    - eval/output_eval.md: 応答内容評価
"""

import os
import sys
import time
import json
import csv
from datetime import datetime
from typing import List, Dict, Tuple
import re

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import mistral_runner, phi_runner

class SimpleRetriever:
    """シンプルなBM25風の文書検索器"""
    
    def __init__(self, corpus: List[Dict[str, str]]):
        self.corpus = corpus
        self.index = self._build_index()
    
    def _build_index(self) -> Dict[str, List[int]]:
        """単語→文書IDのインデックス構築"""
        index = {}
        for i, doc in enumerate(self.corpus):
            words = self._tokenize(doc['content'] + ' ' + doc['title'])
            for word in words:
                if word not in index:
                    index[word] = []
                index[word].append(i)
        return index
    
    def _tokenize(self, text: str) -> List[str]:
        """簡易分かち書き（日本語対応）"""
        # 英数字と漢字ひらがなカタカナを抽出
        words = re.findall(r'[a-zA-Z0-9]+|[ぁ-んァ-ヶー一-龯]+', text.lower())
        return [w for w in words if len(w) > 1]
    
    def retrieve(self, query: str, top_k: int = 2) -> str:
        """クエリに関連する文書を検索"""
        query_words = self._tokenize(query)
        doc_scores = {}
        
        for word in query_words:
            if word in self.index:
                for doc_id in self.index[word]:
                    doc_scores[doc_id] = doc_scores.get(doc_id, 0) + 1
        
        # スコア順でソート
        if not doc_scores:
            # マッチしない場合は最初の文書を返す
            return self.corpus[0]['content']
        
        sorted_docs = sorted(doc_scores.items(), key=lambda x: x[1], reverse=True)
        
        # 上位K件を結合
        contexts = []
        for doc_id, score in sorted_docs[:top_k]:
            contexts.append(f"【{self.corpus[doc_id]['title']}】\n{self.corpus[doc_id]['content']}")
        
        return "\n\n".join(contexts)

class RAGEvaluator:
    """RAG評価メインクラス"""
    
    def __init__(self):
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.eval_dir = "eval"
        self._setup_eval_dir()
    
    def _setup_eval_dir(self):
        """評価結果ディレクトリの初期化"""
        if not os.path.exists(self.eval_dir):
            os.makedirs(self.eval_dir)
        
        # CSVヘッダー初期化
        latency_file = os.path.join(self.eval_dir, f"latency_log_{self.timestamp}.csv")
        with open(latency_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['model', 'query_id', 'latency_ms', 'response_length', 'timestamp'])
    
    def load_data(self) -> Tuple[List[str], List[Dict[str, str]]]:
        """データファイル読み込み"""
        # クエリ読み込み
        with open("prompts/queries.txt", 'r', encoding='utf-8') as f:
            queries = [q.strip() for q in f.readlines() if q.strip()]
        
        # コーパス読み込み
        corpus = []
        with open("data/corpus.jsonl", 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    corpus.append(json.loads(line))
        
        return queries, corpus
    
    def evaluate_model(self, model_name: str, runner, queries: List[str], retriever: SimpleRetriever):
        """単一モデルの評価実行"""
        print(f"\n🔄 {model_name.upper()} モデル評価開始...")
        
        results = []
        latency_file = os.path.join(self.eval_dir, f"latency_log_{self.timestamp}.csv")
        output_file = os.path.join(self.eval_dir, f"output_eval_{self.timestamp}.md")
        
        # 出力ファイルにモデルセクション追加
        with open(output_file, 'a', encoding='utf-8') as f:
            f.write(f"\n# {model_name.upper()} モデル評価結果\n")
            f.write(f"評価時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        for i, query in enumerate(queries):
            print(f"  📝 質問 {i+1}/{len(queries)}: {query[:30]}...")
            
            # コンテキスト検索
            context = retriever.retrieve(query)
            
            # プロンプト構築
            prompt = f"""### Context:
{context}

### Question:
{query}

### Answer:
以下のコンテキストを参考に、質問に対して正確で簡潔な回答をしてください。"""
            
            # モデル実行と時間測定
            start_time = time.time()
            try:
                response = runner.run(prompt)
            except Exception as e:
                response = f"エラー: {str(e)}"
            end_time = time.time()
            
            latency_ms = round((end_time - start_time) * 1000, 2)
            response_length = len(response.split())
            
            # 結果記録
            result = {
                'query_id': i,
                'query': query,
                'context': context,
                'response': response,
                'latency_ms': latency_ms,
                'response_length': response_length
            }
            results.append(result)
            
            # CSV記録
            with open(latency_file, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    model_name, i, latency_ms, response_length, 
                    datetime.now().isoformat()
                ])
            
            # Markdown記録
            with open(output_file, 'a', encoding='utf-8') as f:
                f.write(f"## Q{i+1}: {query}\n\n")
                f.write(f"**応答時間**: {latency_ms}ms  \n")
                f.write(f"**応答長**: {response_length}語  \n\n")
                f.write(f"**コンテキスト**:\n```\n{context[:200]}{'...' if len(context) > 200 else ''}\n```\n\n")
                f.write(f"**応答**:\n{response}\n\n")
                f.write("---\n\n")
            
            print(f"    ⏱️  応答時間: {latency_ms}ms | 応答長: {response_length}語")
        
        return results
    
    def run_benchmark(self):
        """ベンチマーク実行メイン"""
        print("🚀 RAGベンチマーク評価開始")
        print(f"📊 評価ID: {self.timestamp}")
        
        # データ読み込み
        queries, corpus = self.load_data()
        print(f"📖 クエリ数: {len(queries)}")
        print(f"📚 文書数: {len(corpus)}")
        
        # 検索器初期化
        retriever = SimpleRetriever(corpus)
        
        # モデル評価実行
        models = [
            ("mistral", mistral_runner),
            ("phi", phi_runner)
        ]
        
        all_results = {}
        for model_name, runner in models:
            try:
                results = self.evaluate_model(model_name, runner, queries, retriever)
                all_results[model_name] = results
                print(f"✅ {model_name.upper()} 評価完了")
            except Exception as e:
                print(f"❌ {model_name.upper()} 評価エラー: {str(e)}")
                all_results[model_name] = None
        
        # 比較サマリー生成
        self._generate_summary(all_results)
        
        print(f"\n🎯 評価完了！結果は eval/ ディレクトリをご確認ください。")
        print(f"   - latency_log_{self.timestamp}.csv")
        print(f"   - output_eval_{self.timestamp}.md")
        print(f"   - summary_{self.timestamp}.md")
    
    def _generate_summary(self, all_results: Dict):
        """比較サマリー生成"""
        summary_file = os.path.join(self.eval_dir, f"summary_{self.timestamp}.md")
        
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write(f"# RAGベンチマーク比較サマリー\n\n")
            f.write(f"評価日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            if all(results is not None for results in all_results.values()):
                # 性能比較テーブル
                f.write("## 性能比較\n\n")
                f.write("| モデル | 平均応答時間(ms) | 平均応答長(語) | 成功率 |\n")
                f.write("|--------|------------------|----------------|--------|\n")
                
                for model_name, results in all_results.items():
                    if results:
                        avg_latency = sum(r['latency_ms'] for r in results) / len(results)
                        avg_length = sum(r['response_length'] for r in results) / len(results)
                        success_rate = sum(1 for r in results if not r['response'].startswith('エラー')) / len(results)
                        
                        f.write(f"| {model_name.upper()} | {avg_latency:.1f} | {avg_length:.1f} | {success_rate:.1%} |\n")
                
                f.write("\n## 評価指標\n\n")
                f.write("- **応答時間**: プロンプト送信から応答受信までの時間\n")
                f.write("- **応答長**: 生成された応答の単語数\n")
                f.write("- **成功率**: エラーなく応答を生成できた割合\n")
            else:
                f.write("⚠️ 一部のモデル評価でエラーが発生しました。\n")

def main():
    """メイン実行関数"""
    evaluator = RAGEvaluator()
    evaluator.run_benchmark()

if __name__ == "__main__":
    main()