#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Phase 2: 簡単なAgentic RAG実装
反復検索と自律判断機能付きRAGシステム
"""

import os
import sys
import json
import re
import time
from typing import List, Dict, Any, Tuple
from datetime import datetime

# 既存のRAGシステムを拡張
sys.path.append(os.path.join(os.path.dirname(__file__), 'rag_benchmark'))
try:
    from models import mistral_runner, phi_runner
except ImportError:
    # フォールバック: 直接インポート
    sys.path.append(os.path.join(os.path.dirname(__file__), 'rag_benchmark', 'models'))
    import mistral_runner
    import phi_runner

class AgenticRetriever:
    """反復検索可能なエージェント検索器"""
    
    def __init__(self, corpus: List[Dict[str, str]]):
        self.corpus = corpus
        self.index = self._build_index()
        self.search_history = []
    
    def _build_index(self) -> Dict[str, List[int]]:
        """インデックス構築"""
        index = {}
        for i, doc in enumerate(self.corpus):
            words = self._tokenize(doc['content'] + ' ' + doc['title'])
            for word in words:
                if word not in index:
                    index[word] = []
                index[word].append(i)
        return index
    
    def _tokenize(self, text: str) -> List[str]:
        """トークン化"""
        words = re.findall(r'[a-zA-Z0-9]+|[ぁ-んァ-ヶー一-龯]+', text.lower())
        return [w for w in words if len(w) > 1]
    
    def agentic_retrieve(self, original_query: str, runner, max_iterations: int = 3) -> Dict[str, Any]:
        """エージェント駆動の反復検索"""
        
        search_log = []
        all_contexts = []
        current_query = original_query
        
        for iteration in range(max_iterations):
            print(f"    🔍 検索反復 {iteration + 1}/{max_iterations}")
            
            # 1. 現在のクエリで検索実行
            context = self._basic_search(current_query)
            all_contexts.append(context)
            
            # 2. 検索結果を統合
            integrated_context = self._integrate_contexts(all_contexts)
            
            # 3. エージェントに継続判断を依頼
            should_continue, next_query = self._should_continue_search(
                original_query, integrated_context, iteration, runner
            )
            
            search_log.append({
                "iteration": iteration + 1,
                "query": current_query,
                "context_length": len(context),
                "should_continue": should_continue,
                "next_query": next_query
            })
            
            if not should_continue or iteration == max_iterations - 1:
                break
            
            # 4. 次の検索クエリを設定
            current_query = next_query or original_query
            time.sleep(0.5)  # API制限対応
        
        return {
            "final_context": integrated_context,
            "search_iterations": len(search_log),
            "search_log": search_log,
            "total_context_length": len(integrated_context)
        }
    
    def _basic_search(self, query: str, top_k: int = 2) -> str:
        """基本検索（既存のロジック）"""
        query_words = self._tokenize(query)
        doc_scores = {}
        
        for word in query_words:
            if word in self.index:
                for doc_id in self.index[word]:
                    doc_scores[doc_id] = doc_scores.get(doc_id, 0) + 1
        
        if not doc_scores:
            return self.corpus[0]['content']
        
        sorted_docs = sorted(doc_scores.items(), key=lambda x: x[1], reverse=True)
        
        contexts = []
        for doc_id, score in sorted_docs[:top_k]:
            contexts.append(f"【{self.corpus[doc_id]['title']}】\n{self.corpus[doc_id]['content']}")
        
        return "\n\n".join(contexts)
    
    def _integrate_contexts(self, contexts: List[str]) -> str:
        """複数の検索結果を統合"""
        # 重複除去と優先度付け
        unique_sections = []
        seen_titles = set()
        
        for context in contexts:
            sections = context.split('\n\n')
            for section in sections:
                title_match = re.search(r'【(.+?)】', section)
                if title_match:
                    title = title_match.group(1)
                    if title not in seen_titles:
                        unique_sections.append(section)
                        seen_titles.add(title)
                elif section.strip() and section not in unique_sections:
                    unique_sections.append(section)
        
        return "\n\n".join(unique_sections[:5])  # 最大5セクション
    
    def _should_continue_search(self, original_query: str, current_context: str, 
                              iteration: int, runner) -> Tuple[bool, str]:
        """エージェントによる継続判断"""
        
        evaluation_prompt = f"""あなたは情報検索エージェントです。以下の情報を分析してください。

元の質問: {original_query}

現在までに収集した情報:
{current_context[:800]}{'...' if len(current_context) > 800 else ''}

この情報で元の質問に十分答えられますか？
以下の形式で回答してください：

SUFFICIENCY: [YES/NO] - 情報が十分かどうか
REASON: [理由] - 判断の根拠
NEXT_QUERY: [次の検索クエリ] - NOの場合のみ、より具体的な検索クエリ

例：
SUFFICIENCY: NO
REASON: 具体的な数値データが不足している
NEXT_QUERY: 具体的な統計データ"""

        try:
            response = runner.run(evaluation_prompt)
            
            # 回答を解析
            sufficiency = "YES" in response and "SUFFICIENCY: YES" in response
            
            # 次のクエリを抽出
            next_query = None
            if "NEXT_QUERY:" in response:
                next_query_match = re.search(r'NEXT_QUERY:\s*(.+)', response)
                if next_query_match:
                    next_query = next_query_match.group(1).strip()
            
            return not sufficiency, next_query
            
        except Exception as e:
            print(f"    ⚠️ 継続判断エラー: {e}")
            return False, None

class AgenticRAGSystem:
    """Phase 2: 簡単なAgentic RAGシステム"""
    
    def __init__(self):
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.eval_dir = "agentic_eval"
        self._setup_eval_dir()
    
    def _setup_eval_dir(self):
        """評価ディレクトリ作成"""
        if not os.path.exists(self.eval_dir):
            os.makedirs(self.eval_dir)
    
    def load_data(self) -> Tuple[List[str], List[Dict[str, str]]]:
        """データ読み込み"""
        with open("rag_benchmark/prompts/queries.txt", 'r', encoding='utf-8') as f:
            queries = [q.strip() for q in f.readlines() if q.strip()]
        
        corpus = []
        with open("rag_benchmark/data/corpus.jsonl", 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    corpus.append(json.loads(line))
        
        return queries, corpus
    
    def evaluate_agentic_model(self, model_name: str, runner, queries: List[str], 
                              retriever: AgenticRetriever) -> List[Dict[str, Any]]:
        """Agentic RAGモデル評価"""
        print(f"\n🤖 {model_name.upper()} Agentic RAG評価開始...")
        
        results = []
        output_file = os.path.join(self.eval_dir, f"agentic_rag_{model_name}_{self.timestamp}.md")
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"# {model_name.upper()} Agentic RAG評価結果\n")
            f.write(f"評価時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        for i, query in enumerate(queries):
            print(f"  📝 質問 {i+1}/{len(queries)}: {query[:40]}...")
            
            start_time = time.time()
            
            # Agentic検索実行
            search_result = retriever.agentic_retrieve(query, runner)
            context = search_result["final_context"]
            
            # 最終回答生成
            answer_prompt = f"""### Context:
{context}

### Question:
{query}

### Answer:
上記のコンテキストを参考に、質問に対して正確で詳細な回答をしてください。情報が不足している場合はその旨も言及してください。"""
            
            final_answer = runner.run(answer_prompt)
            end_time = time.time()
            
            total_time = round((end_time - start_time) * 1000, 2)
            
            result = {
                "query_id": i,
                "query": query,
                "search_iterations": search_result["search_iterations"],
                "total_time_ms": total_time,
                "final_answer": final_answer,
                "search_log": search_result["search_log"],
                "context_length": search_result["total_context_length"]
            }
            results.append(result)
            
            # 詳細ログ出力
            with open(output_file, 'a', encoding='utf-8') as f:
                f.write(f"## Q{i+1}: {query}\n\n")
                f.write(f"**検索反復数**: {search_result['search_iterations']}回  \n")
                f.write(f"**総処理時間**: {total_time}ms  \n")
                f.write(f"**最終コンテキスト長**: {search_result['total_context_length']}文字  \n\n")
                
                # 検索ログ
                f.write(f"### 🔍 検索プロセス\n")
                for log_entry in search_result["search_log"]:
                    f.write(f"**反復{log_entry['iteration']}**: {log_entry['query']}\n")
                    f.write(f"- 継続判断: {'継続' if log_entry['should_continue'] else '終了'}\n")
                    if log_entry.get('next_query'):
                        f.write(f"- 次のクエリ: {log_entry['next_query']}\n")
                    f.write("\n")
                
                f.write(f"### 💬 最終回答\n{final_answer}\n\n")
                f.write("---\n\n")
            
            print(f"    ⏱️  総時間: {total_time}ms | 検索反復: {search_result['search_iterations']}回")
        
        return results
    
    def run_agentic_evaluation(self):
        """Agentic RAG評価実行"""
        print("🚀 Phase 2: Agentic RAG評価開始")
        print(f"🔬 評価ID: {self.timestamp}")
        
        # データ読み込み
        queries, corpus = self.load_data()
        print(f"📖 クエリ数: {len(queries)}")
        print(f"📚 文書数: {len(corpus)}")
        
        # Agentic検索器初期化
        retriever = AgenticRetriever(corpus)
        
        # モデル評価
        models = [
            ("mistral", mistral_runner),
            ("phi", phi_runner)
        ]
        
        all_results = {}
        for model_name, runner in models:
            try:
                results = self.evaluate_agentic_model(model_name, runner, queries, retriever)
                all_results[model_name] = results
                print(f"✅ {model_name.upper()} Agentic評価完了")
            except Exception as e:
                print(f"❌ {model_name.upper()} 評価エラー: {str(e)}")
                all_results[model_name] = None
        
        # 比較サマリー生成
        self._generate_agentic_summary(all_results)
        
        print(f"\n🎯 Agentic RAG評価完了！結果は {self.eval_dir}/ をご確認ください。")
    
    def _generate_agentic_summary(self, all_results: Dict):
        """Agentic RAG比較サマリー"""
        summary_file = os.path.join(self.eval_dir, f"agentic_summary_{self.timestamp}.md")
        
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("# Agentic RAG性能比較サマリー\n\n")
            f.write(f"評価日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            if all(results is not None for results in all_results.values()):
                f.write("## Phase 2: Agentic RAG性能\n\n")
                f.write("| モデル | 平均処理時間(ms) | 平均検索反復数 | 平均コンテキスト長 |\n")
                f.write("|--------|------------------|----------------|------------------|\n")
                
                for model_name, results in all_results.items():
                    if results:
                        avg_time = sum(r['total_time_ms'] for r in results) / len(results)
                        avg_iterations = sum(r['search_iterations'] for r in results) / len(results)
                        avg_context_len = sum(r['context_length'] for r in results) / len(results)
                        
                        f.write(f"| {model_name.upper()} | {avg_time:.1f} | {avg_iterations:.1f} | {avg_context_len:.0f} |\n")
                
                f.write("\n## Agenticの特徴\n\n")
                f.write("- **反復検索**: エージェントが情報不足を判断して追加検索\n")
                f.write("- **動的終了**: 十分な情報が集まったと判断すると検索終了\n")  
                f.write("- **文脈統合**: 複数回の検索結果を統合して包括的なコンテキスト構築\n")
                f.write("- **自律判断**: 人間の介入なしに検索継続/終了を決定\n")

def main():
    """メイン実行"""
    agentic_system = AgenticRAGSystem()
    agentic_system.run_agentic_evaluation()

if __name__ == "__main__":
    main()