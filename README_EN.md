# Agentic Retrieval Strategy

> Advanced Multi-Strategy RAG Evaluation Framework for LLM Comparison

## 🎯 Overview

This repository implements a comprehensive evaluation framework for **Retrieval-Augmented Generation (RAG)** systems with **Agentic capabilities**, featuring multi-strategy search, confidence evaluation, and autonomous process control.

### Key Features
- **3-Phase RAG Evolution**: Traditional → Simple Agentic → Advanced Multi-Strategy
- **Multi-Strategy Search**: BM25, Semantic, Keyword, Hybrid, Targeted retrieval
- **Confidence Evaluation**: Consistency, Completeness, Relevance scoring
- **Autonomous Decision Making**: Dynamic strategy selection and continuation control
- **Comparative Analysis**: Mistral Small 3.2 vs Phi-4 Mini benchmarking

## 🚀 Quick Start

```bash
# Clone and setup
git clone https://github.com/yourusername/agentic-retrieval-strategy.git
cd agentic-retrieval-strategy

# Environment setup
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# Install dependencies
pip install requests pandas numpy scikit-learn

# Setup Ollama models
ollama pull mistral
ollama pull phi4

# Run advanced Phase 3 evaluation
python phase3_agentic_rag.py
```

## 📊 Latest Results (2025-09-27)

| Model | Avg Time (s) | Iterations | Confidence | Strategy Diversity |
|-------|--------------|------------|------------|-------------------|
| **MISTRAL** | 21.4 | 1.8 | 0.35 | 1.4 |
| **PHI4** | 57.5 | 1.8 | 0.37 | 1.4 |

### Model Characteristics
- **MISTRAL**: ⚡ Fast processing (3x faster), efficiency-focused
- **PHI4**: 🔍 Thorough analysis, slightly higher confidence

## 🏗️ Architecture

```
agentic-retrieval-strategy/
├── 📁 rag_benchmark/          # Phase 1: Traditional RAG
├── 📁 agent_eval/             # Agent evaluation tools
├── 📄 agentic_rag_standalone.py # Phase 2: Simple Agentic RAG
├── 📄 phase3_agentic_rag.py     # Phase 3: Advanced Multi-Strategy
├── 📁 phase3_eval/              # Evaluation results
└── 📁 data/                     # 45-document knowledge base
```

## 🎯 Phase 3: Advanced Features

### Multi-Strategy Retrieval
```python
strategies = {
    'bm25': Statistical relevance ranking,
    'semantic': Vector embedding similarity,
    'keyword': Exact keyword matching,
    'hybrid': Multi-strategy fusion,
    'targeted': Question-type specialized
}
```

### Confidence Evaluation
- **Consistency**: Inter-result coherence
- **Completeness**: Question coverage
- **Relevance**: Search result relevance
- **Scoring**: HIGH (0.7+) / MEDIUM (0.4-0.7) / LOW (<0.4)

### Autonomous Control
- Dynamic strategy selection based on query characteristics
- Confidence-based continuation decisions
- Iterative refinement with maximum 4 iterations

## 📚 Dataset

- **Knowledge Base**: 45 documents across AI/ML, technology, and policy domains
- **Query Set**: 5 evaluation questions covering diverse topics
- **Format**: JSONL for documents, plain text for queries

## 🛠️ Technical Stack

- **Python 3.12+** - Core implementation
- **Ollama API** - Local LLM execution
- **scikit-learn** - BM25 and ML utilities
- **pandas/numpy** - Data processing and analysis

## 📈 Evaluation Framework

### 5 Assessment Dimensions
1. **⏱️ Latency**: Response time and throughput
2. **🎯 Quality**: Answer accuracy and usefulness
3. **🔧 Tool Selection**: Appropriate strategy usage
4. **🤖 Autonomy**: Self-directed decision making
5. **📊 Confidence**: Information reliability scoring

## 🔬 Research Applications

- **Academic**: RAG system performance standards, Agentic AI behavior analysis
- **Industry**: Enterprise RAG deployment guidelines, AI model selection
- **Development**: New RAG method benchmarking, confidence algorithms

## 🤝 Contributing

We welcome contributions! Please see our [contributing guidelines](CONTRIBUTING.md) for details.

### Extension Points
- **New Models**: Easy addition of Ollama-compatible models
- **Search Strategies**: Custom retrieval algorithm implementation
- **Evaluation Metrics**: Additional assessment dimensions
- **Datasets**: Domain-specific knowledge bases

## 📄 License

MIT License - See [LICENSE](LICENSE) file for details

## 📞 Support

- **Issues**: GitHub Issues for questions and bug reports
- **Discussions**: GitHub Discussions for community interaction
- **Documentation**: Comprehensive guides in `/docs`

## 🎯 Citation

If you use this framework in your research, please cite:

```bibtex
@software{agentic_retrieval_strategy,
  title={Agentic Retrieval Strategy: Multi-Strategy RAG Evaluation Framework},
  author={Your Name},
  year={2025},
  url={https://github.com/yourusername/agentic-retrieval-strategy}
}
```

---

**Built with ❤️ for the AI Research Community**

*Reproducible • Recordable • Comparable*