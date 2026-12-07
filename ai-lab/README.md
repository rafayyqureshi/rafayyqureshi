# AI Engineering Lab

Twenty runnable reference projects for applied machine learning, retrieval, AI evaluation and model monitoring. Each project includes a Python CLI, a synthetic fixture and an automated example test. All twenty run offline using the Python standard library.

```sh
cd ai-lab
python verify.py
```

| Project | Area | What it demonstrates |
| --- | --- | --- |
| [Evidence Search](evidence-search/) | Retrieval | Rank passages with BM25 and return passage IDs alongside scores. |
| [Rank Fusion Lab](rank-fusion-lab/) | Retrieval | Merge multiple search result lists with weighted reciprocal rank fusion. |
| [Retrieval Scorecard](retrieval-scorecard/) | Evaluation | Measure recall, reciprocal rank and normalized discounted cumulative gain at k. |
| [Prompt Regression](prompt-regression/) | Evaluation | Check recorded model outputs against text and exact JSON expectations. |
| [Context Packer](context-packer/) | LLM Systems | Select the highest-value combination of passages under a supplied token budget. |
| [Model Cost Ledger](model-cost-ledger/) | LLM Systems | Calculate exact token charges by model and currency using user-provided prices. |
| [Citation Audit](citation-audit/) | Evaluation | Verify that supplied quotes appear in their cited source passages. |
| [Roman Urdu Router](roman-urdu-router/) | Applied ML | Learn support-ticket intents with a multinomial Naive Bayes classifier. |
| [Record Linker](record-linker/) | Applied ML | Find similar names with Unicode normalization and trigram similarity. |
| [Embedding Neighbors](embedding-neighbors/) | Retrieval | Rank precomputed embedding vectors with exact cosine similarity. |
| [Drift Watch](drift-watch/) | Model Monitoring | Compute population stability index across explicit feature bins. |
| [Calibration Lab](calibration-lab/) | Evaluation | Calculate binary Brier score and expected calibration error by confidence bin. |
| [Threshold Studio](threshold-studio/) | Evaluation | Pick an operating threshold for scored predictions using asymmetric error costs. |
| [Seasonal Forecast](seasonal-forecast/) | Applied ML | Backtest a seasonal-naive forecaster and predict the next periods. |
| [Anomaly Window](anomaly-window/) | Model Monitoring | Flag time-series outliers with a rolling median and median absolute deviation. |
| [Redaction Review](redaction-review/) | Data Quality | Detect candidate email addresses and phone-like strings before annotation. |
| [Annotation Agreement](annotation-agreement/) | Data Quality | Calculate two-rater Cohen kappa and review label disagreements. |
| [Grouped Splitter](grouped-splitter/) | Data Quality | Assign entire groups to a reproducible train-test split to reduce leakage. |
| [Diversity Reranker](diversity-reranker/) | Retrieval | Rerank candidates using maximal marginal relevance with cached embeddings. |
| [Frequent Itemsets](frequent-itemsets/) | Applied ML | Mine frequent baskets with Apriori and compute confidence and lift for association rules. |
