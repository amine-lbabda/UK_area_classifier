# UK area classifier demo
<video controls src="assets/20261212-1331-00.5145922.mp4" title="Application demo"></video>
This project was built based on official data collected from the UK DFT's 5 years collision history from 2021 to 2025 to explore what are the most factors that could lead to classify an area in United Kingdom in order to estimate the investments needed for a specific area type to be put for enhancing the infrastructure. 

## 1. Data collection and cleaning process

The data which the moodel was trained on was the 2021-2025 collision data found on UK official portal in which we downloaded the collisions dataset because it contains useful informations and also, our target: **urban_rural_area**. 

The data exploration showed that we have a class imbalance of the target as well as a near complete dataset with a very low percentage of nulls for the target and also, during the data cleaning process, we have dropped some columns with large percentage of nulls and we opted for an imputation for the others using the most frequent as strategy.

As per the data, I have been using the open source data which comes from the UK office for national statistics, UK DFT official datasets and finally, using some custom tools which i'll be sharing soon. 

## 2. Training model and selection 

We trained over 11 models specialized in classification task such as LogisticRegression, K-Nearest Neighbors, RandomForest, XGBoost, CatBoost,... in which we picked up the best model based on 3 metrics: accuracy, precision and ROC-AUC curve in order to measure the quality of our models. 

Below is a comparatif table of the models and also a plot showing the best models in terms of ROC-AUC score 

| Model | Accuracy | Precision |
| ------| ---------| ----------|
| KNN | 0.83 | 0.85 |
| SVM | 0.73 | 0.63 |
| Logistic Regression | 0.82 | 0.88 |
| Naive Bayes | 0.84 | 0.87 |
| Decision Tree | 0.89 | 0.89 |
| XGBoost | 0.90 | 0.91 |
| RandomForest | 0.90 | 0.91 |
| ExtraTrees | 0.87 | 0.89 |
| HistGradientBoosting | 0.87 | 0.89 |
| LightGBM | 0.87 | 0.90 |
| CatBoost | 0.90 | 0.92 |
| Kumo Tabular | 0.81 | 0.79 |


Fig1. Table comparaison between the models used


![ROC-AUC scores](assets/image.png)

Fig2. ROC-AUC scores for different models. 


We can see that the best model in performance is the **CatBoost** model for our classification task. 

## 3. Technologies used to build the demo and the experiments

| Library | Purpose |
|---------|---------|
| ![streamlit](assets/image-1.png) | Used to built the interface | 
| ![catboost](assets/image-2.png) | Used to load the model and train it |
| ![XGBOOST](assets/image-3.png) | Used to train XGBOOST |
| ![scikit-learn](assets/image-4.png) | Used to train a large set of classifiers |
| ![lightGBM](assets/image-5.png) | Used to train the lightGBM model |
| ![sdm](assets/logo_light.svg)<br> **Structured data models** | Used to train the KumoTabular foundation model |

## 4. Further features to work on

So we worked on an unsupervised learning model to profile the severity profiles and we are going to document it further after the integration of it in our demo.

Also, we are going to try an enhanced algorithm of K-Means called E-means but with the balanced version in order to explore a new profile etc.


## 4. Acknowledgments

I would like to thank  everyone who supported me, helped me or even encouraged me in this project I worked on personally, it's been 14 weeks with a lot of frustrations, errors, doubting but this will never be achieved without support of my family, my collegues, my mentors whom they guided me throughout doubts to be on the right track and having the best results I could have. 


**NOTE:** For the AI usage, it was used mostly for enhancing further the UI of the demo and for the streamlit functionalities exploration. 

# UPDATES:
- Now added the powerBI dashboard using the streamlit library plots and **plotty**
- Restructuring the project to use the following tree:
```text
├── app
│   ├── pages
│   │   ├── dashboard.py
│   │   ├── prediction.py
│   ├── utils
│   │   ├── format_number.py
│   ├── categories.py
│   ├── constants.py
│   ├── lookups.py
│   ├── main.py
├── experiments_ml
│   ├── data_clean_local_DW.ipynb
│   ├── experiments.ipynb
├── models
│   ├── model_urban_rural
├── utils
│   ├── __init__.py
│   ├── bounderies_police.py
├── .gitignore
├── .python-version
├── pyproject.toml
├── README.md
├── uv.lock
```


## REFERENCES

- [structured-data-models](https://github.com/NVIDIA/structured-data-models)
- [streamlit documentation](https://streamlit.io/)
- [Scikit-learn documentation](https://scikit-learn.org/stable/index.html)
- [LightGBM documentation](https://lightgbm.readthedocs.io/en/stable/)
- [CatBoost documenatation](https://catboost.ai/docs/en/)
- [XGBoost documentation](https://xgboost.readthedocs.io/en/stable/)
- [e-means: outperforming k-means (in one-tenth the epochs) Bessa et al. (2026)](https://arxiv.org/abs/2611.09501).
- [E-means blog by META FAIR](https://e-means.github.io/)




