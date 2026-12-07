<img src="https://raw.githubusercontent.com/rafayyqureshi/rafayyqureshi/main/assets/profile-banner.svg" width="100%" alt="Rafay Qureshi · Software engineer in Pakistan · Applied ML and full-stack development" />

I build software for messy inputs, from Roman Urdu support messages to vessel position reports. My work spans Python APIs, model evaluation and web interfaces.

[Engineering portfolio](https://github.com/rafayyqureshi/rafay-portfolio) · [AI Engineering Lab](https://github.com/rafayyqureshi/rafayyqureshi/tree/main/ai-lab)

## Featured case study · Routing Roman Urdu support tickets

A customer writes *“mera paisa waapis bhej do.”* The intended queue is refunds. My word-based classifier picked account. That spelling variant is one of five errors you can inspect in the evaluation.

| Evaluation on 24 synthetic tickets | Correct | Macro-F1 |
| --- | ---: | ---: |
| Majority-class baseline | 6 / 24 | 0.100 |
| Multinomial Naive Bayes | **19 / 24** | **0.792** |

The four queues cover account, delivery, payment and refunds. Train and test tickets are published alongside the code. The benchmark runs offline with Python’s standard library.

[Read the case study](https://github.com/rafayyqureshi/rafayyqureshi/tree/main/ai-lab/roman-urdu-router) · [Inspect the five errors](https://github.com/rafayyqureshi/rafayyqureshi/blob/main/ai-lab/roman-urdu-router/results.json) · [Run the benchmark](https://github.com/rafayyqureshi/rafayyqureshi/blob/main/ai-lab/roman-urdu-router/benchmark.py)

## Selected engineering work

| Project | What to inspect |
| --- | --- |
| [AIS Stream](https://github.com/rafayyqureshi/aisstream) | Trace vessel telemetry through a Flask API into trajectories and collision-risk calculations. |
| [EmotionSense](https://github.com/rafayyqureshi/EmotionSense) | Inspect CSV validation, inference sources and the API test suite. |
| [Evidence Search](https://github.com/rafayyqureshi/rafayyqureshi/tree/main/ai-lab/evidence-search) | Follow a BM25 query from token counts to ranked, passage IDs. |

## Interface work

<table>
<tr>
<td width="50%" valign="top">
<a href="https://github.com/rafayyqureshi/kanso-storefront"><img src="https://raw.githubusercontent.com/rafayyqureshi/kanso-storefront/main/docs/preview.webp" alt="Kanso storefront screenshot" width="420" /></a>
<strong><a href="https://github.com/rafayyqureshi/kanso-storefront">Kanso — ecommerce storefront</a></strong><br />
Product filters, shopping bag, quantities and totals.
</td>
<td width="50%" valign="top">
<a href="https://github.com/rafayyqureshi/pulse-analytics"><img src="https://raw.githubusercontent.com/rafayyqureshi/pulse-analytics/main/docs/preview.webp" alt="Pulse analytics dashboard screenshot" width="420" /></a>
<strong><a href="https://github.com/rafayyqureshi/pulse-analytics">Pulse — analytics dashboard</a></strong><br />
Reporting periods, interactive charts and subscription search.
</td>
</tr>
</table>

Both interfaces use illustrative data. The [full portfolio](https://github.com/rafayyqureshi/rafay-portfolio) includes more screens and project source.

Open to software engineering roles and freelance projects.
