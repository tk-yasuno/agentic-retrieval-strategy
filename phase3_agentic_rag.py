#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Phase 3: 高度なAgentic RAGシステム
- 検索戦略の多様化（異なるアルゴリズム選択）
- 情報信頼度評価
- マルチホップ推論
"""

import os
import json
import re
import time
import requests
import math
from collections import Counter
from typing import List, Dict, Any, Tuple, Optional
from datetime import datetime
from enum import Enum

class SearchStrategy(Enum):
    """検索戦略の種類"""
    BM25 = "bm25"
    SEMANTIC = "semantic"
    KEYWORD = "keyword"
    HYBRID = "hybrid"
    TARGETED = "targeted"

class ConfidenceLevel(Enum):
    """信頼度レベル"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class AdvancedModelRunner:
    """高度なモデルランナー（Phase 3）"""
    
    def __init__(self, model_name: str, ollama_url: str = "http://localhost:11434"):
        self.model_name = model_name
        self.ollama_url = ollama_url
        self.max_tokens = 512
        self.temperature = 0.7
        self.request_count = 0
    
    def run(self, prompt: str, temperature: Optional[float] = None) -> str:
        """プロンプト実行（温度設定可能）"""
        self.request_count += 1
        temp = temperature if temperature is not None else self.temperature
        
        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model_name,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "num_predict": self.max_tokens,
                        "temperature": temp
                    }
                },
                timeout=60
            )
            if response.status_code == 200:
                return response.json().get("response", "応答エラー")
            else:
                return f"API エラー: {response.status_code}"
        except Exception as e:
            return f"接続エラー: {str(e)}"

class MultiStrategyRetriever:
    """多戦略検索器（Phase 3）"""
    
    def __init__(self, corpus: List[Dict[str, str]]):
        self.corpus = corpus
        self.bm25_index = self._build_bm25_index()
        self.keyword_index = self._build_keyword_index()
        self.search_history = []
        
        # BM25パラメータ
        self.k1 = 1.5
        self.b = 0.75
        self.avg_doc_len = sum(len(doc['content'].split()) for doc in corpus) / len(corpus)
    
    def _build_bm25_index(self) -> Dict[str, Dict[int, int]]:
        """BM25用インデックス構築"""
        index = {}
        for doc_id, doc in enumerate(self.corpus):
            words = self._tokenize(doc['content'] + ' ' + doc['title'])
            word_count = Counter(words)
            
            for word, count in word_count.items():
                if word not in index:
                    index[word] = {}
                index[word][doc_id] = count
        
        return index
    
    def _build_keyword_index(self) -> Dict[str, List[int]]:
        """キーワード用インデックス構築"""
        index = {}
        for doc_id, doc in enumerate(self.corpus):
            words = self._tokenize(doc['content'] + ' ' + doc['title'])
            for word in set(words):  # 重複除去
                if word not in index:
                    index[word] = []
                index[word].append(doc_id)
        
        return index
    
    def _tokenize(self, text: str) -> List[str]:
        """トークン化"""
        words = re.findall(r'[a-zA-Z0-9]+|[ぁ-んァ-ヶー一-龯]+', text.lower())
        return [w for w in words if len(w) > 1]
    
    def advanced_retrieve(self, original_query: str, model_runner: AdvancedModelRunner, 
                         max_iterations: int = 4) -> Dict[str, Any]:
        """高度なマルチ戦略検索"""
        
        search_log = []
        all_results = []
        confidence_history = []
        current_query = original_query
        
        for iteration in range(max_iterations):
            print(f"    🔍 検索反復 {iteration + 1}/{max_iterations}")
            
            # 1. 検索戦略の選択
            strategy = self._select_search_strategy(
                original_query, current_query, iteration, search_log, model_runner
            )
            
            # 2. 選択された戦略で検索実行
            search_result = self._execute_search_strategy(
                current_query, strategy, top_k=3
            )
            
            # 3. 情報信頼度評価
            confidence_eval = self._evaluate_information_confidence(
                search_result, original_query, model_runner
            )
            
            all_results.append({
                "iteration": iteration + 1,
                "query": current_query,
                "strategy": strategy.value,
                "results": search_result,
                "confidence": confidence_eval
            })
            
            # 4. 結果統合
            integrated_context = self._integrate_multi_strategy_results(all_results)
            
            # 5. 継続判断と次戦略決定
            should_continue, next_query, next_strategy_hint = self._advanced_continuation_decision(
                original_query, integrated_context, all_results, iteration, model_runner
            )
            
            search_log.append({
                "iteration": iteration + 1,
                "query": current_query,
                "strategy": strategy.value,
                "confidence": confidence_eval,
                "should_continue": should_continue,
                "next_query": next_query,
                "strategy_hint": next_strategy_hint
            })
            
            confidence_history.append(confidence_eval['overall_confidence'])
            
            if not should_continue or iteration == max_iterations - 1:
                print(f"    ✅ 検索終了 (反復{iteration + 1}回, 戦略: {strategy.value})")
                break
            
            # 6. 次の検索準備
            current_query = next_query or original_query
            time.sleep(0.5)
        
        # 7. 最終信頼度スコア計算
        final_confidence = self._calculate_final_confidence(confidence_history, all_results)
        
        return {
            "final_context": integrated_context,
            "search_iterations": len(search_log),
            "search_log": search_log,
            "confidence_progression": confidence_history,
            "final_confidence": final_confidence,
            "strategies_used": list(set(log['strategy'] for log in search_log)),
            "total_context_length": len(integrated_context)
        }
    
    def _select_search_strategy(self, original_query: str, current_query: str, 
                               iteration: int, search_log: List[Dict], 
                               model_runner: AdvancedModelRunner) -> SearchStrategy:
        """動的検索戦略選択"""
        
        if iteration == 0:
            # 初回は質問の性質を分析して戦略決定
            return self._analyze_query_for_strategy(original_query, model_runner)
        
        # 2回目以降は過去の結果を分析して戦略決定
        strategy_prompt = f"""あなたは情報検索戦略アドバイザーです。

元の質問: {original_query}
現在のクエリ: {current_query}
過去の検索結果: {len(search_log)}回実行済み

過去に使用した戦略: {[log['strategy'] for log in search_log]}

次に最適な検索戦略を選択してください：

1. bm25: 関連度重視のランキング検索
2. semantic: 意味的類似性検索  
3. keyword: キーワード完全一致検索
4. hybrid: 複数戦略の組み合わせ
5. targeted: 特定分野に特化した検索

回答形式: STRATEGY: [戦略名]
理由: [選択理由]"""

        try:
            response = model_runner.run(strategy_prompt, temperature=0.3)
            
            # 戦略抽出
            if "STRATEGY:" in response.upper():
                strategy_line = [line for line in response.split('\n') 
                               if 'STRATEGY:' in line.upper()][0]
                strategy_name = strategy_line.split(':', 1)[1].strip().lower()
                
                for strategy in SearchStrategy:
                    if strategy_name in strategy.value:
                        print(f"      🎯 選択戦略: {strategy.value}")
                        return strategy
            
            # フォールバック: 反復回数に基づく戦略選択
            strategies = [SearchStrategy.BM25, SearchStrategy.SEMANTIC, 
                         SearchStrategy.HYBRID, SearchStrategy.TARGETED]
            return strategies[iteration % len(strategies)]
            
        except Exception as e:
            print(f"    ⚠️ 戦略選択エラー: {e}")
            return SearchStrategy.BM25
    
    def _analyze_query_for_strategy(self, query: str, model_runner: AdvancedModelRunner) -> SearchStrategy:
        """質問分析に基づく初期戦略選択"""
        query_lower = query.lower()
        
        # ヒューリスティックな戦略選択
        if any(kw in query_lower for kw in ['具体的', '数値', '統計', 'データ']):
            return SearchStrategy.TARGETED
        elif any(kw in query_lower for kw in ['概要', '全般', '種類', '分類']):
            return SearchStrategy.BM25
        elif any(kw in query_lower for kw in ['違い', '比較', '関係']):
            return SearchStrategy.HYBRID
        else:
            return SearchStrategy.SEMANTIC
    
    def _execute_search_strategy(self, query: str, strategy: SearchStrategy, 
                                top_k: int = 3) -> List[Dict[str, Any]]:
        """戦略別検索実行"""
        
        if strategy == SearchStrategy.BM25:
            return self._bm25_search(query, top_k)
        elif strategy == SearchStrategy.SEMANTIC:
            return self._semantic_search(query, top_k)
        elif strategy == SearchStrategy.KEYWORD:
            return self._keyword_search(query, top_k)
        elif strategy == SearchStrategy.HYBRID:
            return self._hybrid_search(query, top_k)
        elif strategy == SearchStrategy.TARGETED:
            return self._targeted_search(query, top_k)
        else:
            return self._bm25_search(query, top_k)  # デフォルト
    
    def _bm25_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """BM25検索"""
        query_words = self._tokenize(query)
        doc_scores = {}
        
        for word in query_words:
            if word in self.bm25_index:
                # IDF計算
                df = len(self.bm25_index[word])
                idf = math.log((len(self.corpus) - df + 0.5) / (df + 0.5))
                
                for doc_id, tf in self.bm25_index[word].items():
                    doc_len = len(self.corpus[doc_id]['content'].split())
                    
                    # BM25スコア計算
                    score = idf * (tf * (self.k1 + 1)) / (
                        tf + self.k1 * (1 - self.b + self.b * doc_len / self.avg_doc_len)
                    )
                    
                    doc_scores[doc_id] = doc_scores.get(doc_id, 0) + score
        
        # 上位K件を返す
        sorted_docs = sorted(doc_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        
        return [{
            "doc_id": doc_id,
            "title": self.corpus[doc_id]['title'],
            "content": self.corpus[doc_id]['content'],
            "score": score,
            "method": "bm25"
        } for doc_id, score in sorted_docs]
    
    def _semantic_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """意味検索（シンプル版）"""
        # シンプルな共起ベース意味検索
        query_words = set(self._tokenize(query))
        doc_scores = {}
        
        for doc_id, doc in enumerate(self.corpus):
            doc_words = set(self._tokenize(doc['content'] + ' ' + doc['title']))
            
            # Jaccard類似度
            intersection = len(query_words & doc_words)
            union = len(query_words | doc_words)
            similarity = intersection / union if union > 0 else 0
            
            # コンテンツ長で重み付け
            content_bonus = min(len(doc['content']) / 200, 1.0)
            doc_scores[doc_id] = similarity * (1 + content_bonus)
        
        sorted_docs = sorted(doc_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        
        return [{
            "doc_id": doc_id,
            "title": self.corpus[doc_id]['title'],
            "content": self.corpus[doc_id]['content'],
            "score": score,
            "method": "semantic"
        } for doc_id, score in sorted_docs]
    
    def _keyword_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """キーワード完全一致検索"""
        query_words = self._tokenize(query)
        doc_matches = {}
        
        for word in query_words:
            if word in self.keyword_index:
                for doc_id in self.keyword_index[word]:
                    doc_matches[doc_id] = doc_matches.get(doc_id, 0) + 1
        
        # マッチ数でソート
        sorted_docs = sorted(doc_matches.items(), key=lambda x: x[1], reverse=True)[:top_k]
        
        return [{
            "doc_id": doc_id,
            "title": self.corpus[doc_id]['title'],
            "content": self.corpus[doc_id]['content'],
            "score": matches,
            "method": "keyword"
        } for doc_id, matches in sorted_docs]
    
    def _hybrid_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """ハイブリッド検索（複数戦略の組み合わせ）"""
        # BM25とセマンティック検索を組み合わせ
        bm25_results = self._bm25_search(query, top_k * 2)
        semantic_results = self._semantic_search(query, top_k * 2)
        
        # スコア正規化と統合
        combined_scores = {}
        
        # BM25結果（重み0.6）
        if bm25_results:
            max_bm25 = max(r['score'] for r in bm25_results)
            for result in bm25_results:
                doc_id = result['doc_id']
                normalized_score = result['score'] / max_bm25 if max_bm25 > 0 else 0
                combined_scores[doc_id] = combined_scores.get(doc_id, 0) + normalized_score * 0.6
        
        # セマンティック結果（重み0.4）
        if semantic_results:
            max_semantic = max(r['score'] for r in semantic_results)
            for result in semantic_results:
                doc_id = result['doc_id']
                normalized_score = result['score'] / max_semantic if max_semantic > 0 else 0
                combined_scores[doc_id] = combined_scores.get(doc_id, 0) + normalized_score * 0.4
        
        # 上位K件を選択
        sorted_docs = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        
        return [{
            "doc_id": doc_id,
            "title": self.corpus[doc_id]['title'],
            "content": self.corpus[doc_id]['content'],
            "score": score,
            "method": "hybrid"
        } for doc_id, score in sorted_docs]
    
    def _targeted_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """特化検索（質問タイプ別最適化）"""
        query_lower = query.lower()
        
        # 技術的質問の場合
        if any(kw in query_lower for kw in ['技術', 'アルゴリズム', 'システム', '手法']):
            # より技術的なキーワードに重み付け
            tech_keywords = ['学習', 'アルゴリズム', 'システム', 'データ', '処理', '分析']
            return self._weighted_keyword_search(query, tech_keywords, top_k)
        
        # 歴史・概念的質問の場合  
        elif any(kw in query_lower for kw in ['歴史', '発展', '変遷', '始まり']):
            history_keywords = ['年', '時代', '開発', '研究', '始まり', '発展']
            return self._weighted_keyword_search(query, history_keywords, top_k)
        
        # 応用・実用的質問の場合
        elif any(kw in query_lower for kw in ['応用', '実用', '活用', '利用']):
            application_keywords = ['応用', '実用', '分野', '活用', '利点', 'メリット']
            return self._weighted_keyword_search(query, application_keywords, top_k)
        
        else:
            # デフォルトはBM25
            return self._bm25_search(query, top_k)
    
    def _weighted_keyword_search(self, query: str, weight_keywords: List[str], 
                                top_k: int) -> List[Dict[str, Any]]:
        """重み付きキーワード検索"""
        query_words = self._tokenize(query)
        doc_scores = {}
        
        for doc_id, doc in enumerate(self.corpus):
            doc_content = (doc['content'] + ' ' + doc['title']).lower()
            score = 0
            
            # 通常のクエリワード
            for word in query_words:
                if word in doc_content:
                    score += 1
            
            # 重み付きキーワード（2倍の重み）
            for keyword in weight_keywords:
                if keyword in doc_content:
                    score += 2
            
            if score > 0:
                doc_scores[doc_id] = score
        
        sorted_docs = sorted(doc_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        
        return [{
            "doc_id": doc_id,
            "title": self.corpus[doc_id]['title'],
            "content": self.corpus[doc_id]['content'],
            "score": score,
            "method": "targeted"
        } for doc_id, score in sorted_docs]
    
    def _evaluate_information_confidence(self, search_results: List[Dict[str, Any]], 
                                        original_query: str, 
                                        model_runner: AdvancedModelRunner) -> Dict[str, Any]:
        """情報信頼度評価"""
        
        if not search_results:
            return {
                "overall_confidence": 0.0,
                "confidence_level": ConfidenceLevel.LOW,
                "factors": {"no_results": True}
            }
        
        # 1. 情報の一貫性評価
        consistency_score = self._evaluate_consistency(search_results)
        
        # 2. 情報の完全性評価
        completeness_score = self._evaluate_completeness(search_results, original_query)
        
        # 3. 情報の関連性評価
        relevance_score = self._evaluate_relevance(search_results, original_query, model_runner)
        
        # 4. 総合信頼度計算
        overall_confidence = (
            consistency_score * 0.3 + 
            completeness_score * 0.3 + 
            relevance_score * 0.4
        )
        
        # 5. 信頼度レベル判定
        if overall_confidence >= 0.8:
            confidence_level = ConfidenceLevel.HIGH
        elif overall_confidence >= 0.5:
            confidence_level = ConfidenceLevel.MEDIUM
        else:
            confidence_level = ConfidenceLevel.LOW
        
        return {
            "overall_confidence": overall_confidence,
            "confidence_level": confidence_level,
            "factors": {
                "consistency": consistency_score,
                "completeness": completeness_score,
                "relevance": relevance_score
            },
            "result_count": len(search_results)
        }
    
    def _evaluate_consistency(self, search_results: List[Dict[str, Any]]) -> float:
        """情報の一貫性評価"""
        if len(search_results) < 2:
            return 0.7  # 単一結果の場合は中程度
        
        # シンプルな一貫性評価: 共通キーワードの割合
        all_contents = [result['content'] + ' ' + result['title'] for result in search_results]
        all_words = []
        for content in all_contents:
            all_words.extend(self._tokenize(content))
        
        word_counts = Counter(all_words)
        common_words = [word for word, count in word_counts.items() if count >= len(search_results) * 0.5]
        
        consistency = len(common_words) / len(set(all_words)) if all_words else 0
        return min(consistency * 2, 1.0)  # 0-1の範囲に正規化
    
    def _evaluate_completeness(self, search_results: List[Dict[str, Any]], query: str) -> float:
        """情報の完全性評価"""
        # 質問キーワードのカバー率
        query_words = set(self._tokenize(query))
        covered_words = set()
        
        for result in search_results:
            content_words = set(self._tokenize(result['content'] + ' ' + result['title']))
            covered_words.update(query_words & content_words)
        
        coverage = len(covered_words) / len(query_words) if query_words else 0
        
        # 情報量も考慮
        total_content_length = sum(len(result['content']) for result in search_results)
        length_score = min(total_content_length / 500, 1.0)  # 500文字を基準
        
        return (coverage * 0.7 + length_score * 0.3)
    
    def _evaluate_relevance(self, search_results: List[Dict[str, Any]], query: str, 
                           model_runner: AdvancedModelRunner) -> float:
        """情報の関連性評価（LLMベース）"""
        
        # 簡易版: 検索スコアの平均を使用
        if search_results and all('score' in result for result in search_results):
            scores = [result['score'] for result in search_results]
            avg_score = sum(scores) / len(scores)
            max_possible_score = max(scores) if scores else 1
            
            return min(avg_score / max_possible_score, 1.0) if max_possible_score > 0 else 0.5
        
        return 0.5  # デフォルト値
    
    def _integrate_multi_strategy_results(self, all_results: List[Dict[str, Any]]) -> str:
        """マルチ戦略結果統合"""
        integrated_sections = []
        seen_docs = set()
        
        # 信頼度順で統合
        for result_set in all_results:
            confidence = result_set['confidence']['overall_confidence']
            strategy = result_set['strategy']
            
            for result in result_set['results']:
                doc_id = result['doc_id']
                if doc_id not in seen_docs:
                    confidence_indicator = self._get_confidence_indicator(confidence)
                    section = f"【{result['title']}】 {confidence_indicator} ({strategy})\n{result['content']}"
                    integrated_sections.append(section)
                    seen_docs.add(doc_id)
        
        return "\n\n".join(integrated_sections[:6])  # 最大6セクション
    
    def _get_confidence_indicator(self, confidence: float) -> str:
        """信頼度インジケーター"""
        if confidence >= 0.8:
            return "🔵"  # 高信頼度
        elif confidence >= 0.5:
            return "🟡"  # 中信頼度
        else:
            return "🔴"  # 低信頼度
    
    def _advanced_continuation_decision(self, original_query: str, context: str, 
                                      all_results: List[Dict[str, Any]], iteration: int,
                                      model_runner: AdvancedModelRunner) -> Tuple[bool, str, str]:
        """高度な継続判断"""
        
        # 信頼度履歴分析
        confidence_scores = [r['confidence']['overall_confidence'] for r in all_results]
        avg_confidence = sum(confidence_scores) / len(confidence_scores)
        
        # 早期終了条件
        if avg_confidence >= 0.8 and len(all_results) >= 2:
            return False, None, None
        
        if iteration >= 3:  # 最大反復制限
            return False, None, None
        
        # LLMによる継続判断
        strategies_used = [r['strategy'] for r in all_results]
        continuation_prompt = f"""情報検索継続判断を行ってください。

元の質問: {original_query}

これまでの検索:
- 実行回数: {len(all_results)}回
- 使用戦略: {', '.join(strategies_used)}
- 平均信頼度: {avg_confidence:.2f}

現在の情報:
{context[:600]}{'...' if len(context) > 600 else ''}

判断してください:
CONTINUE: [YES/NO] - 検索を継続するか
REASON: [理由] - 判断根拠
NEXT_QUERY: [次の検索クエリ] - YESの場合
STRATEGY_HINT: [推奨戦略] - YESの場合、次に使うべき戦略のヒント

例:
CONTINUE: YES  
REASON: 数値データが不足、より具体的な情報が必要
NEXT_QUERY: 統計データ 具体的数値
STRATEGY_HINT: targeted"""

        try:
            response = model_runner.run(continuation_prompt, temperature=0.2)
            
            should_continue = "CONTINUE: YES" in response.upper()
            next_query = None
            strategy_hint = None
            
            if should_continue:
                # 次のクエリを抽出
                for line in response.split('\n'):
                    if 'NEXT_QUERY:' in line.upper():
                        next_query = line.split(':', 1)[1].strip()
                    elif 'STRATEGY_HINT:' in line.upper():
                        strategy_hint = line.split(':', 1)[1].strip()
            
            print(f"      🤖 継続判断: {'継続' if should_continue else '終了'} (信頼度: {avg_confidence:.2f})")
            
            return should_continue, next_query, strategy_hint
            
        except Exception as e:
            print(f"    ⚠️ 継続判断エラー: {e}")
            return avg_confidence < 0.6, None, None
    
    def _calculate_final_confidence(self, confidence_history: List[float], 
                                   all_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """最終信頼度スコア計算"""
        if not confidence_history:
            return {"score": 0.0, "level": ConfidenceLevel.LOW}
        
        # 信頼度の向上傾向を評価
        if len(confidence_history) > 1:
            trend = confidence_history[-1] - confidence_history[0]
        else:
            trend = 0
        
        # 最終信頼度 = 最新の信頼度 + 向上傾向ボーナス
        final_score = confidence_history[-1] + max(trend * 0.1, 0)
        final_score = min(final_score, 1.0)
        
        # レベル判定
        if final_score >= 0.8:
            level = ConfidenceLevel.HIGH
        elif final_score >= 0.5:
            level = ConfidenceLevel.MEDIUM
        else:
            level = ConfidenceLevel.LOW
        
        return {
            "score": final_score,
            "level": level,
            "trend": trend,
            "max_confidence": max(confidence_history),
            "strategy_diversity": len(set(r['strategy'] for r in all_results))
        }

class Phase3AgenticRAG:
    """Phase 3: 高度なAgentic RAGシステム"""
    
    def __init__(self):
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.eval_dir = "phase3_eval"
        self._setup_eval_dir()
    
    def _setup_eval_dir(self):
        """評価ディレクトリ作成"""
        if not os.path.exists(self.eval_dir):
            os.makedirs(self.eval_dir)
    
    def load_data(self) -> Tuple[List[str], List[Dict[str, str]]]:
        """データ読み込み"""
        queries_file = "rag_benchmark/prompts/queries.txt"
        corpus_file = "rag_benchmark/data/corpus.jsonl"
        
        if not os.path.exists(queries_file) or not os.path.exists(corpus_file):
            print("⚠️ データファイルが見つかりません")
            return [], []
        
        with open(queries_file, 'r', encoding='utf-8') as f:
            queries = [q.strip() for q in f.readlines() if q.strip()]
        
        corpus = []
        with open(corpus_file, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    corpus.append(json.loads(line))
        
        return queries, corpus
    
    def evaluate_phase3_model(self, model_name: str, model_runner: AdvancedModelRunner, 
                             queries: List[str], retriever: MultiStrategyRetriever) -> List[Dict[str, Any]]:
        """Phase 3モデル評価"""
        print(f"\n🚀 {model_name.upper()} Phase 3評価開始...")
        
        results = []
        output_file = os.path.join(self.eval_dir, f"phase3_{model_name}_{self.timestamp}.md")
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"# {model_name.upper()} Phase 3 Agentic RAG評価\n")
            f.write(f"評価時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        for i, query in enumerate(queries):
            print(f"  📝 質問 {i+1}/{len(queries)}: {query[:40]}...")
            
            start_time = time.time()
            
            # Phase 3高度検索実行
            search_result = retriever.advanced_retrieve(query, model_runner)
            context = search_result["final_context"]
            
            # 最終回答生成（信頼度を考慮）
            final_confidence = search_result["final_confidence"]
            confidence_level = final_confidence["level"].value
            
            answer_prompt = f"""コンテキスト (信頼度: {final_confidence['score']:.2f}):
{context}

質問: {query}

上記のコンテキストの信頼度は{confidence_level}レベルです。
この信頼度を考慮して、質問に対する回答を生成してください。
不確実な部分があれば明記してください。"""
            
            final_answer = model_runner.run(answer_prompt)
            end_time = time.time()
            
            total_time = round((end_time - start_time) * 1000, 2)
            
            result = {
                "query_id": i,
                "query": query,
                "search_iterations": search_result["search_iterations"],
                "total_time_ms": total_time,
                "final_answer": final_answer,
                "search_log": search_result["search_log"],
                "confidence_progression": search_result["confidence_progression"],
                "final_confidence": final_confidence,
                "strategies_used": search_result["strategies_used"],
                "context_length": search_result["total_context_length"],
                "model_requests": model_runner.request_count
            }
            results.append(result)
            
            # 詳細ログ出力
            self._log_phase3_results(output_file, i+1, query, search_result, 
                                   final_answer, total_time)
            
            print(f"    ⏱️  総時間: {total_time}ms | 反復: {search_result['search_iterations']}回")
            print(f"    🎯 戦略: {', '.join(search_result['strategies_used'])}")
            print(f"    📊 最終信頼度: {final_confidence['score']:.2f} ({final_confidence['level'].value})")
        
        return results
    
    def _log_phase3_results(self, output_file: str, question_num: int, query: str,
                           search_result: Dict[str, Any], final_answer: str, total_time: float):
        """Phase 3結果ログ出力"""
        
        with open(output_file, 'a', encoding='utf-8') as f:
            f.write(f"## Q{question_num}: {query}\n\n")
            
            # 基本指標
            f.write(f"**検索反復数**: {search_result['search_iterations']}回  \n")
            f.write(f"**総処理時間**: {total_time}ms  \n")
            f.write(f"**使用戦略**: {', '.join(search_result['strategies_used'])}  \n")
            f.write(f"**最終信頼度**: {search_result['final_confidence']['score']:.2f} ({search_result['final_confidence']['level'].value})  \n\n")
            
            # 信頼度変遷
            confidence_history = search_result['confidence_progression']
            f.write(f"**信頼度変遷**: {' → '.join([f'{c:.2f}' for c in confidence_history])}  \n\n")
            
            # 検索プロセス詳細
            f.write("### 🔍 詳細検索プロセス\n\n")
            for log_entry in search_result["search_log"]:
                f.write(f"**反復{log_entry['iteration']}**: {log_entry['strategy']}\n")
                f.write(f"- クエリ: {log_entry['query']}\n")
                f.write(f"- 信頼度: {log_entry['confidence']['overall_confidence']:.2f} ({log_entry['confidence']['confidence_level'].value})\n")
                f.write(f"- 継続判断: {'継続' if log_entry['should_continue'] else '終了'}\n")
                if log_entry.get('next_query'):
                    f.write(f"- 次のクエリ: {log_entry['next_query']}\n")
                if log_entry.get('strategy_hint'):
                    f.write(f"- 戦略ヒント: {log_entry['strategy_hint']}\n")
                f.write("\n")
            
            # 最終回答
            f.write("### 💬 最終回答\n")
            f.write(f"{final_answer}\n\n")
            f.write("---\n\n")
    
    def run_phase3_evaluation(self):
        """Phase 3評価実行"""
        print("🚀 Phase 3: 高度なAgentic RAG評価開始")
        print(f"🔬 評価ID: {self.timestamp}")
        
        # データ読み込み
        queries, corpus = self.load_data()
        if not queries or not corpus:
            print("❌ データファイルが見つかりません")
            return
        
        print(f"📖 クエリ数: {len(queries)}")
        print(f"📚 文書数: {len(corpus)}")
        
        # 高度検索器初期化
        retriever = MultiStrategyRetriever(corpus)
        
        # モデル設定
        models = [
            ("mistral", AdvancedModelRunner("mistral")),
            ("phi4", AdvancedModelRunner("phi4"))
        ]
        
        all_results = {}
        for model_name, runner in models:
            try:
                results = self.evaluate_phase3_model(model_name, runner, queries, retriever)
                all_results[model_name] = results
                print(f"✅ {model_name.upper()} Phase 3評価完了")
                print(f"    📊 総API呼び出し数: {runner.request_count}回")
            except Exception as e:
                print(f"❌ {model_name.upper()} 評価エラー: {str(e)}")
                all_results[model_name] = None
        
        # Phase 3比較サマリー生成
        self._generate_phase3_summary(all_results)
        
        print(f"\n🎯 Phase 3評価完了！結果は {self.eval_dir}/ をご確認ください。")
    
    def _generate_phase3_summary(self, all_results: Dict):
        """Phase 3比較サマリー生成"""
        summary_file = os.path.join(self.eval_dir, f"phase3_summary_{self.timestamp}.md")
        
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("# Phase 3: 高度なAgentic RAG比較サマリー\n\n")
            f.write(f"評価日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            valid_results = {k: v for k, v in all_results.items() if v is not None}
            
            if valid_results:
                f.write("## 高度な性能指標\n\n")
                f.write("| モデル | 平均処理時間(ms) | 平均反復数 | 平均最終信頼度 | 戦略多様性 | API呼び出し数 |\n")
                f.write("|--------|------------------|------------|----------------|------------|---------------|\n")
                
                for model_name, results in valid_results.items():
                    if results:
                        avg_time = sum(r['total_time_ms'] for r in results) / len(results)
                        avg_iterations = sum(r['search_iterations'] for r in results) / len(results)
                        avg_confidence = sum(r['final_confidence']['score'] for r in results) / len(results)
                        avg_strategies = sum(len(r['strategies_used']) for r in results) / len(results)
                        total_requests = results[0]['model_requests'] if results else 0
                        
                        f.write(f"| {model_name.upper()} | {avg_time:.1f} | {avg_iterations:.1f} | {avg_confidence:.2f} | {avg_strategies:.1f} | {total_requests} |\n")
                
                f.write("\n## Phase 3の革新的特徴\n\n")
                f.write("### 🎯 **検索戦略多様化**\n")
                f.write("- **BM25**: 関連度重視のランキング検索\n")
                f.write("- **Semantic**: 意味的類似性検索\n")
                f.write("- **Keyword**: キーワード完全一致検索\n")
                f.write("- **Hybrid**: 複数戦略の組み合わせ\n")
                f.write("- **Targeted**: 質問タイプ別特化検索\n\n")
                
                f.write("### 📊 **情報信頼度評価**\n")
                f.write("- **一貫性評価**: 複数結果間の整合性\n")
                f.write("- **完全性評価**: 質問カバー率と情報量\n")
                f.write("- **関連性評価**: 検索結果の質問適合度\n")
                f.write("- **信頼度レベル**: HIGH/MEDIUM/LOWの3段階\n\n")
                
                f.write("### 🔄 **自律的プロセス**\n")
                f.write("- **動的戦略選択**: 質問特性に応じた戦略自動選択\n")
                f.write("- **信頼度ベース継続判断**: 情報品質に応じた検索終了\n")
                f.write("- **マルチ戦略統合**: 異なる手法の結果を統合\n")
                f.write("- **信頼度インジケーター**: 🔵🟡🔴で情報品質を可視化\n")
                
            else:
                f.write("⚠️ 評価でエラーが発生しました。\n")

def main():
    """メイン実行"""
    phase3_system = Phase3AgenticRAG()
    phase3_system.run_phase3_evaluation()

if __name__ == "__main__":
    main()