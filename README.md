<img src="https://raw.githubusercontent.com/rafayyqureshi/rafayyqureshi/main/assets/profile-banner.svg" width="100%" alt="Rafay Qureshi · Software engineer in Pakistan · Applied ML and full-stack development">

I build Python APIs, machine learning pipelines and web interfaces. I’m based in Multan, Pakistan, and open to software engineering roles and freelance work.

[Portfolio](https://rafay-qureshi.netlify.app/) · [Contact me](https://rafay-qureshi.netlify.app/#contact)

## Selected machine learning work

### [EmotionSense2](https://github.com/rafayyqureshi/EmotionSense2) · Text classification

I trained a six-class English emotion classifier on 15,969 social media posts. I removed duplicate token sequences across splits, selected regularization on validation data and exported the fitted weights for local inference in Python and JavaScript.

| Held-out evaluation | Accuracy | Macro F1 |
| --- | ---: | ---: |
| Majority label | 34.64% | 0.086 |
| TF-IDF + logistic regression | **88.82%** | **0.844** |

The test set contains 1,986 texts. Surprise was the hardest class, with F1 of 0.699 across 65 examples. The model uses word counts, so negation and sarcasm remain difficult.

[Classify a sentence](https://rafay-qureshi.netlify.app/#emotion) · [Training code](https://github.com/rafayyqureshi/EmotionSense2/blob/main/benchmark.py) · [Confusion matrix](https://github.com/rafayyqureshi/EmotionSense2/blob/main/metrics.json)

### [AIS Stream](https://github.com/rafayyqureshi/aisstream) · Maritime forecasting

How far off will a vessel’s projected position be in one minute? I used 84,702 historical AIS reports from Gothenburg to build a regression experiment. I split by vessel so the model never saw reports from the 17 test ships during training.

Across 1,794 held-out cases, the random forest estimated the size of the forecast miss with **21.75 m mean absolute error**, compared with 34.80 m for the training median. The data covers one port on one day. Other regions and conditions remain untested.

[Explore observations](https://rafay-qureshi.netlify.app/#ais) · [Reproduce the evaluation](https://github.com/rafayyqureshi/aisstream/blob/main/evaluate_ais.py) · [Inspect metrics](https://github.com/rafayyqureshi/aisstream/blob/main/metrics.json)
