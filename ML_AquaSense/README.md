# AquaSense Machine Learning Mini Project: Smart Suggestions & Intelligent Water Resource Governance
**DKTE Society's Textile & Engineering Institute, Ichalkaranji**  
**Department of Computer Science & Engineering | Machine Learning Lab Mini Project**

---

## 📌 Executive Project Overview
The **AquaSense ML Mini Project** integrates the entire 10-experiment academic curriculum from the Machine Learning laboratory into the active AquaSense Digital Twin ecosystem. It upgrades the system from standard hardcoded rules to an adaptive, data-driven multi-model intelligence suite.

The system continuously processes simulated and telemetry sensor feeds (Main Input, Multi-Zone Flow Rates across Kitchen, Bathroom, and Garden, Tank Level, Temperature, Rainfall, and incident text logs) to autonomously deliver **Smart Water Suggestions**, proactive **Leak & Burst Mitigation**, **Demand Forecasting**, and **Continuous Aeration Optimization**.

---

## 🔬 Curriculum Experiment Mapping (EXP 01 - EXP 10)

| Experiment | Title in Curriculum | AquaSense ML Application | Machine Learning Technique & Key Results |
|---|---|---|---|
| **EXP 01** | *Study & Installation of Python, NumPy, Pandas* | Telemetry data ingestion & pipeline for 60-day residential usage | 1,440 hourly telemetry timestamps processed, missing value treatment, EDA visualizations |
| **EXP 02** | *Simple Linear Regression* | Modeling correlation between total discharge flow and conserved liters | $y = 9.9599x - 2.4578$ ($R^2 = 0.8537$). Estimates water savings dynamically |
| **EXP 03** | *Multiple Linear Regression* | Multi-zone household water demand forecasting | Inputs: Hour, Weekend, Temp, Rain, Kitchen, Bathroom, Garden ($R^2 = 1.0000$, MSE $= 0.0000$) |
| **EXP 04** | *Logistic Regression* | Binary pipe burst & creeping leak anomaly detection | Standardized telemetry vectors, balanced class weights, **Accuracy: 88.1%** |
| **EXP 05** | *Multiclass Classification* | 4-Tier Conservation Policy Selection (Optimal, Moderate, Aggressive, Emergency) | Multinomial Logistic Regression, **Accuracy: 99.7%** across operational conservation regimes |
| **EXP 06** | *Neural Networks (ANN / MLP)* | Continuous dynamic aeration controller (non-linear throttle) | Architecture: `MLPRegressor(4 -> 32 -> 16 -> 1)`, ReLU activation, **$R^2 = 0.9670$** |
| **EXP 07** | *Support Vector Classifier (SVC)* | Incident ticket & maintenance log classification | TF-IDF (1-2 ngrams) + Linear SVM Hyperplane, **Accuracy: 100.0%** across 4 issue categories |
| **EXP 08** | *Decision Tree Classifier* | Feature importance & explainable water governance decision rules | Gini Impurity, Max Depth 5, **Accuracy: 100.0%**. Identified Bathroom Flow & Tank Level as primary drivers |
| **EXP 09** | *Random Forest Classifier* | Multi-class fault root-cause diagnosis (Pipe Burst, Seepage, Night Leak) | 100-tree ensemble with balanced bagging, **Accuracy: 98.6%** |
| **EXP 10** | *Hierarchical Document Clustering* | Unsupervised agglomerative grouping of incident reports | TF-IDF representation, Ward linkage matrix, Dendrogram visualization |

---

## 🏗️ Architecture & Directory Structure
The mini project is modularized under [`/Users/krishmahajan/Desktop/Aquasense/ML_AquaSense`](file:///Users/krishmahajan/Desktop/Aquasense/ML_AquaSense):

```
ML_AquaSense/
├── generate_dataset.py                    # 60-day realistic diurnal telemetry & ticket generator
├── train_all_experiments.py               # Complete training, validation & evaluation pipeline
├── build_notebook.py                      # Jupyter notebook generator script
├── AquaSense_ML_Mini_Project_Complete_Lab_Suite.ipynb # Master interactive notebook with all 10 experiments
├── inference_engine.py                    # Unified inference engine for real-time deployment
├── experiment_results.json                # Complete metric logs and reports
├── aquasense_telemetry_60d.csv            # 1,440-row hourly dataset
├── aquasense_incident_tickets.csv         # 135-record incident tickets dataset
├── saved_models/                          # Serialized scikit-learn models & scalers
│   ├── exp02_simple_lr.joblib
│   ├── exp03_multiple_lr.joblib
│   ├── exp04_logistic_clf.joblib
│   ├── exp04_scaler.joblib
│   ├── exp05_multiclass_clf.joblib
│   ├── exp05_scaler.joblib
│   ├── exp06_neural_network.joblib
│   ├── exp06_scaler.joblib
│   ├── exp07_svc_text_clf.joblib
│   ├── exp07_tfidf_vectorizer.joblib
│   ├── exp08_decision_tree.joblib
│   ├── exp09_random_forest.joblib
│   └── exp10_hierarchical_clustering.joblib
└── evaluation_plots/                      # Publication/Viva quality plots
    ├── exp01_telemetry_profile.png
    ├── exp02_simple_linear_regression.png
    ├── exp03_multiple_linear_regression.png
    ├── exp04_logistic_confusion_matrix.png
    ├── exp06_neural_network_loss.png
    ├── exp08_decision_tree_feature_importance.png
    └── exp10_hierarchical_dendrogram.png
```

---

## ⚡ Integration with AquaSense Logic Gateway
The inference engine is connected to [`simple_mockup/backend/server.py`](file:///Users/krishmahajan/Desktop/Aquasense/simple_mockup/backend/server.py).
During `/api/data` calls, the server invokes `generate_suggestions()`:
1. Feeds real-time zone telemetry (kitchen, bathroom, garden, tank level, time of day) into the trained ensemble.
2. Generates dynamic suggestions:
   - Throttling recommendations backed by the Neural Network aerator.
   - Leak and Pipe Burst emergency alerts powered by the Random Forest and Logistic classifiers.
   - Water saving estimates computed by the Simple Linear Regression model.
   - Forward-looking consumption forecast generated by the Multiple Linear Regression model.
3. Automatically triggers emergency shutdown / Telegram notification flags upon critical anomalies.

---

## 🚀 How to Run the Mini Project

### 1. Run Complete Training Suite
```bash
python3 /Users/krishmahajan/Desktop/Aquasense/ML_AquaSense/train_all_experiments.py
```

### 2. Test Real-Time Inference
```bash
python3 /Users/krishmahajan/Desktop/Aquasense/ML_AquaSense/inference_engine.py
```

### 3. Open the Interactive Lab Notebook
```bash
jupyter notebook /Users/krishmahajan/Desktop/Aquasense/ML_AquaSense/AquaSense_ML_Mini_Project_Complete_Lab_Suite.ipynb
```

### 4. Run the AquaSense Backend Server with ML
```bash
cd /Users/krishmahajan/Desktop/Aquasense/simple_mockup/backend
python3 server.py
```
