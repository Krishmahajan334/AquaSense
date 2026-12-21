import os
import json

def create_notebook():
    notebook_dict = {
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "# AquaSense: Machine Learning Mini Project (Complete Curriculum EXP 01 - EXP 10)\n",
                    "### Department of Computer Science & Engineering, DKTE Society's Textile and Engineering Institute, Ichalkaranji\n",
                    "**Project Title**: AquaSense — Smart Suggestions & Intelligent Water Resource Governance Digital Twin  \n",
                    "**Curriculum Mapping**: Direct and full implementation of all 10 ML Lab Experiments for Smart Water Suggestions.\n",
                    "\n",
                    "---\n",
                    "### 🔬 Laboratory Experiments Overview:\n",
                    "1. **EXP 01**: Study & Setup of Python, NumPy, and Pandas Pipeline for Telemetry Data Exploration\n",
                    "2. **EXP 02**: Simple Linear Regression — Flow Rate vs. Estimated Water Savings\n",
                    "3. **EXP 03**: Multiple Linear Regression — Multi-Zone Household Demand Forecasting\n",
                    "4. **EXP 04**: Logistic Regression — Binary Pipe Leakage & Anomaly Detection\n",
                    "5. **EXP 05**: Multiclass Classification — 4-Tier Water Conservation Policy Recommendation\n",
                    "6. **EXP 06**: Artificial Neural Networks (MLP) — Dynamic Continuous Aeration Control\n",
                    "7. **EXP 07**: Support Vector Classifier (SVC) — NLP Classification of Maintenance Incident Tickets\n",
                    "8. **EXP 08**: Decision Tree Classifier — Feature Importance & Explainable Threshold Rules\n",
                    "9. **EXP 09**: Random Forest Classifier — Ensemble Pipe Burst, Leak, & Night Flow Diagnosis\n",
                    "10. **EXP 10**: Hierarchical Document Clustering — Unsupervised Ticket & Anomaly Grouping with Dendrogram"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# 1. Environment and Library Imports\n",
                    "import numpy as np\n",
                    "import pandas as pd\n",
                    "import matplotlib.pyplot as plt\n",
                    "import joblib\n",
                    "\n",
                    "from sklearn.model_selection import train_test_split\n",
                    "from sklearn.preprocessing import StandardScaler\n",
                    "from sklearn.linear_model import LinearRegression, LogisticRegression\n",
                    "from sklearn.neural_network import MLPRegressor\n",
                    "from sklearn.svm import SVC\n",
                    "from sklearn.tree import DecisionTreeClassifier, export_text\n",
                    "from sklearn.ensemble import RandomForestClassifier\n",
                    "from sklearn.feature_extraction.text import TfidfVectorizer\n",
                    "from sklearn.cluster import AgglomerativeClustering\n",
                    "from scipy.cluster.hierarchy import dendrogram, linkage\n",
                    "from sklearn.metrics import mean_squared_error, r2_score, accuracy_score, classification_report, confusion_matrix\n",
                    "\n",
                    "print(\"✅ ML Libraries imported successfully!\")"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 📊 EXP 01: Python, NumPy & Pandas Pipeline for AquaSense Telemetry Exploration"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Load 60-Day Telemetry Dataset\n",
                    "df_telemetry = pd.read_csv('aquasense_telemetry_60d.csv')\n",
                    "print(f\"Dataset Shape: {df_telemetry.shape} (Hours recorded: {len(df_telemetry)})\")\n",
                    "df_telemetry.head()"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Statistical Analysis with NumPy & Pandas\n",
                    "stats_cols = ['MainInputFlow_Lmin', 'TotalOutputFlow_Lmin', 'KitchenFlow_Lmin', 'BathroomFlow_Lmin', 'GardenFlow_Lmin', 'TankLevel_Pct', 'WaterSaved_L']\n",
                    "df_telemetry[stats_cols].describe()"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 📈 EXP 02: Simple Linear Regression (Flow Rate vs. Water Savings)"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Independent Variable X: TotalOutputFlow_Lmin\n",
                    "# Dependent Variable y: WaterSaved_L\n",
                    "X_exp02 = df_telemetry[['TotalOutputFlow_Lmin']].values\n",
                    "y_exp02 = df_telemetry['WaterSaved_L'].values\n",
                    "\n",
                    "X_tr2, X_te2, y_tr2, y_te2 = train_test_split(X_exp02, y_exp02, test_size=0.2, random_state=42)\n",
                    "lr_simple = LinearRegression()\n",
                    "lr_simple.fit(X_tr2, y_tr2)\n",
                    "\n",
                    "pred2 = lr_simple.predict(X_te2)\n",
                    "r2_exp02 = r2_score(y_te2, pred2)\n",
                    "print(f\"Fitted Line: y = {lr_simple.coef_[0]:.4f} * x + {lr_simple.intercept_:.4f}\")\n",
                    "print(f\"R² Score: {r2_exp02:.4f}\")\n",
                    "\n",
                    "plt.figure(figsize=(8, 4.5))\n",
                    "plt.scatter(X_te2, y_te2, alpha=0.4, color='#3498db', label='Observations')\n",
                    "plt.plot(X_te2, pred2, color='#e74c3c', lw=2, label=f'Model Fit (R²={r2_exp02:.2f})')\n",
                    "plt.title('EXP 02: Simple Linear Regression - Output Flow vs Water Saved')\n",
                    "plt.xlabel('Total Output Flow (L/min)')\n",
                    "plt.ylabel('Water Saved (L)')\n",
                    "plt.legend()\n",
                    "plt.grid(True, alpha=0.3)\n",
                    "plt.show()"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 🌐 EXP 03: Multiple Linear Regression (Multi-Zone Demand Forecasting)"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "features_exp03 = ['Hour', 'IsWeekend', 'Temperature_C', 'Rainfall_mm', 'KitchenFlow_Lmin', 'BathroomFlow_Lmin', 'GardenFlow_Lmin']\n",
                    "X_exp03 = df_telemetry[features_exp03].values\n",
                    "y_exp03 = df_telemetry['DailyConsumption_L'].values\n",
                    "\n",
                    "X_tr3, X_te3, y_tr3, y_te3 = train_test_split(X_exp03, y_exp03, test_size=0.2, random_state=42)\n",
                    "lr_multi = LinearRegression()\n",
                    "lr_multi.fit(X_tr3, y_tr3)\n",
                    "\n",
                    "pred3 = lr_multi.predict(X_te3)\n",
                    "r2_exp03 = r2_score(y_te3, pred3)\n",
                    "print(f\"EXP 03 Multiple Linear Regression R² Score: {r2_exp03:.4f}\")\n",
                    "for feat, coef in zip(features_exp03, lr_multi.coef_):\n",
                    "    print(f\"  Coefficient for {feat:20s}: {coef:.4f}\")"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 🚨 EXP 04: Logistic Regression (Binary Leak & Anomaly Detection)"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "features_exp04 = ['Hour', 'TotalOutputFlow_Lmin', 'TankLevel_Pct', 'KitchenFlow_Lmin', 'BathroomFlow_Lmin', 'GardenFlow_Lmin']\n",
                    "X_exp04 = df_telemetry[features_exp04].values\n",
                    "y_exp04 = df_telemetry['IsAnomaly'].values\n",
                    "\n",
                    "X_tr4, X_te4, y_tr4, y_te4 = train_test_split(X_exp04, y_exp04, test_size=0.25, random_state=42, stratify=y_exp04)\n",
                    "scaler4 = StandardScaler()\n",
                    "X_tr4_sc = scaler4.fit_transform(X_tr4)\n",
                    "X_te4_sc = scaler4.transform(X_te4)\n",
                    "\n",
                    "clf_log = LogisticRegression(class_weight='balanced', random_state=42)\n",
                    "clf_log.fit(X_tr4_sc, y_tr4)\n",
                    "\n",
                    "pred4 = clf_log.predict(X_te4_sc)\n",
                    "print(f\"EXP 04 Logistic Regression Accuracy: {accuracy_score(y_te4, pred4):.4f}\")\n",
                    "print(classification_report(y_te4, pred4, target_names=['Normal', 'Anomaly']))"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 🎯 EXP 05: Multiclass Classification (Conservation Mode Policy Tiers)"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "features_exp05 = ['TotalOutputFlow_Lmin', 'TankLevel_Pct', 'KitchenFlow_Lmin', 'BathroomFlow_Lmin', 'GardenFlow_Lmin']\n",
                    "X_exp05 = df_telemetry[features_exp05].values\n",
                    "y_exp05 = df_telemetry['ConservationTier'].values\n",
                    "\n",
                    "X_tr5, X_te5, y_tr5, y_te5 = train_test_split(X_exp05, y_exp05, test_size=0.25, random_state=42, stratify=y_exp05)\n",
                    "scaler5 = StandardScaler()\n",
                    "X_tr5_sc = scaler5.fit_transform(X_tr5)\n",
                    "X_te5_sc = scaler5.transform(X_te5)\n",
                    "\n",
                    "clf_multi = LogisticRegression(max_iter=1000, random_state=42)\n",
                    "clf_multi.fit(X_tr5_sc, y_tr5)\n",
                    "\n",
                    "pred5 = clf_multi.predict(X_te5_sc)\n",
                    "print(f\"EXP 05 Multiclass Accuracy: {accuracy_score(y_te5, pred5):.4f}\")\n",
                    "print(classification_report(y_te5, pred5, target_names=['Optimal', 'Moderate Aeration', 'Aggressive Conservation', 'Emergency Shutdown']))"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 🧠 EXP 06: Neural Network (Multi-Layer Perceptron for Dynamic Aeration)"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "features_exp06 = ['TankLevel_Pct', 'TotalOutputFlow_Lmin', 'Hour', 'Temperature_C']\n",
                    "X_exp06 = df_telemetry[features_exp06].values\n",
                    "y_exp06 = df_telemetry['AerationLevel_Pct'].values\n",
                    "\n",
                    "X_tr6, X_te6, y_tr6, y_te6 = train_test_split(X_exp06, y_exp06, test_size=0.2, random_state=42)\n",
                    "scaler6 = StandardScaler()\n",
                    "X_tr6_sc = scaler6.fit_transform(X_tr6)\n",
                    "X_te6_sc = scaler6.transform(X_te6)\n",
                    "\n",
                    "mlp = MLPRegressor(hidden_layer_sizes=(32, 16), activation='relu', max_iter=1000, random_state=42)\n",
                    "mlp.fit(X_tr6_sc, y_tr6)\n",
                    "\n",
                    "pred6 = mlp.predict(X_te6_sc)\n",
                    "print(f\"EXP 06 Neural Network R² Score: {r2_score(y_te6, pred6):.4f}\")\n",
                    "print(f\"Converged in {mlp.n_iter_} epochs.\")"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 💬 EXP 07: Support Vector Classifier (SVM Text Classification of Maintenance Tickets)"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "df_tickets = pd.read_csv('aquasense_incident_tickets.csv')\n",
                    "X_txt = df_tickets['Description'].values\n",
                    "y_txt = df_tickets['Category'].values\n",
                    "\n",
                    "X_tr7, X_te7, y_tr7, y_te7 = train_test_split(X_txt, y_txt, test_size=0.25, random_state=42, stratify=y_txt)\n",
                    "tfidf = TfidfVectorizer(ngram_range=(1, 2), stop_words='english')\n",
                    "X_tr7_vec = tfidf.fit_transform(X_tr7)\n",
                    "X_te7_vec = tfidf.transform(X_te7)\n",
                    "\n",
                    "svc = SVC(kernel='linear', probability=True, random_state=42)\n",
                    "svc.fit(X_tr7_vec, y_tr7)\n",
                    "\n",
                    "pred7 = svc.predict(X_te7_vec)\n",
                    "print(f\"EXP 07 SVM Accuracy: {accuracy_score(y_te7, pred7):.4f}\")\n",
                    "print(classification_report(y_te7, pred7))"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 🌲 EXP 08: Decision Tree (Feature Importance & Explainable Threshold Rules)"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "features_exp08 = ['Hour', 'Temperature_C', 'Rainfall_mm', 'TotalOutputFlow_Lmin', 'TankLevel_Pct', 'KitchenFlow_Lmin', 'BathroomFlow_Lmin', 'GardenFlow_Lmin']\n",
                    "X_exp08 = df_telemetry[features_exp08].values\n",
                    "y_exp08 = df_telemetry['ConservationTier'].values\n",
                    "\n",
                    "X_tr8, X_te8, y_tr8, y_te8 = train_test_split(X_exp08, y_exp08, test_size=0.2, random_state=42, stratify=y_exp08)\n",
                    "dt = DecisionTreeClassifier(criterion='gini', max_depth=5, random_state=42)\n",
                    "dt.fit(X_tr8, y_tr8)\n",
                    "\n",
                    "pred8 = dt.predict(X_te8)\n",
                    "print(f\"EXP 08 Decision Tree Accuracy: {accuracy_score(y_te8, pred8):.4f}\")\n",
                    "print(\"\\n=== Feature Importances (Gini) ===\")\n",
                    "for f, imp in sorted(zip(features_exp08, dt.feature_importances_), key=lambda x: x[1], reverse=True):\n",
                    "    print(f\"  {f:25s}: {imp:.4f}\")"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 🌲🌲 EXP 09: Random Forest Classifier (Ensemble Pipe Burst & Leak Diagnosis)"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "features_exp09 = ['Hour', 'Temperature_C', 'Rainfall_mm', 'MainInputFlow_Lmin', 'TotalOutputFlow_Lmin', 'TankLevel_Pct', 'KitchenFlow_Lmin', 'BathroomFlow_Lmin', 'GardenFlow_Lmin']\n",
                    "X_exp09 = df_telemetry[features_exp09].values\n",
                    "y_exp09 = df_telemetry['AnomalyType'].values\n",
                    "\n",
                    "X_tr9, X_te9, y_tr9, y_te9 = train_test_split(X_exp09, y_exp09, test_size=0.25, random_state=42, stratify=y_exp09)\n",
                    "rf = RandomForestClassifier(n_estimators=100, max_depth=8, class_weight='balanced', random_state=42)\n",
                    "rf.fit(X_tr9, y_tr9)\n",
                    "\n",
                    "pred9 = rf.predict(X_te9)\n",
                    "print(f\"EXP 09 Random Forest Accuracy: {accuracy_score(y_te9, pred9):.4f}\")\n",
                    "print(classification_report(y_te9, pred9))"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 🌿 EXP 10: Hierarchical Document Clustering (Ticket & Incident Dendrogram)"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "descriptions = list(df_tickets['Description'].drop_duplicates())[:20]\n",
                    "tfidf10 = TfidfVectorizer(max_features=40, stop_words='english')\n",
                    "X_dense = tfidf10.fit_transform(descriptions).toarray()\n",
                    "\n",
                    "Z = linkage(X_dense, method='ward')\n",
                    "short_labels = [d[:32] + '...' if len(d) > 32 else d for d in descriptions]\n",
                    "\n",
                    "plt.figure(figsize=(10, 6))\n",
                    "dendrogram(Z, labels=short_labels, orientation='left', leaf_font_size=9)\n",
                    "plt.title('EXP 10: Hierarchical Clustering Dendrogram of Support Tickets')\n",
                    "plt.xlabel('Euclidean Distance (Ward Linkage)')\n",
                    "plt.ylabel('Ticket Summaries')\n",
                    "plt.tight_layout()\n",
                    "plt.show()"
                ]
            }
        ],
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python",
                "version": "3.13"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 4
    }
    
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'AquaSense_ML_Mini_Project_Complete_Lab_Suite.ipynb')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(notebook_dict, f, indent=2)
    print(f"✅ Generated master Jupyter notebook at: {out_path}")

if __name__ == '__main__':
    create_notebook()
