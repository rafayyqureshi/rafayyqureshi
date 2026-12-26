<img src="https://raw.githubusercontent.com/rafayyqureshi/rafayyqureshi/main/assets/profile-banner.svg" width="100%" alt="Rafay Qureshi · Software engineer in Pakistan · Applied ML and full-stack development">

I build Python APIs, machine learning pipelines and web interfaces. I’m based in Multan, Pakistan, and open to software engineering roles and freelance work.

[Portfolio](https://rafay-qureshi-studio.netlify.app/) · [Contact me](https://rafay-qureshi-studio.netlify.app/#contact)

## Selected projects

### [AIS Stream](https://github.com/rafayyqureshi/aisstream) · Maritime data

How close will two vessels get if each maintains its speed and course? I built a Flask prototype that processes AIS reports, plots trajectories and estimates the closest point of approach.

[Trace the incoming messages](https://github.com/rafayyqureshi/aisstream/blob/main/ais_stream.py) · [Inspect the geometry](https://github.com/rafayyqureshi/aisstream/blob/main/cpa_utils.py) · [Try a simulated crossing](https://rafay-qureshi-studio.netlify.app/#work)

### [EmotionSense2](https://github.com/rafayyqureshi/EmotionSense2) · Natural language processing

I built a training and evaluation workflow for BERT and GPT classifiers across six emotions. A Streamlit interface lets you compare predictions from local checkpoints or explore the interface with clearly labeled sample scores.

[Read the training code](https://github.com/rafayyqureshi/EmotionSense2/blob/main/src/train.py) · [View BERT training curves](https://github.com/rafayyqureshi/EmotionSense2/blob/main/results/BERT_Emotion_Classifier_training_curves.png)

## An experiment in Roman Urdu

Would a support system recognize *“mera paisa waapis bhej do”* as a refund request? My classifier sent it to the account queue. I published the errors alongside the scores so readers can see which phrases the model missed.

| Model | Correct routes | Macro F1 |
| --- | ---: | ---: |
| Majority baseline | 6 / 24 | 0.100 |
| Multinomial Naive Bayes | 19 / 24 | 0.792 |

This small benchmark uses 32 synthetic training tickets and 24 synthetic test tickets across four queues. It runs offline with Python’s standard library.

[Run the benchmark](https://github.com/rafayyqureshi/rafayyqureshi/blob/main/ai-lab/roman-urdu-router/benchmark.py) · [Inspect the five errors](https://github.com/rafayyqureshi/rafayyqureshi/blob/main/ai-lab/roman-urdu-router/results.json)
