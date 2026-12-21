"""
AquaSense Machine Learning Experiments Suite (EXP 01 - EXP 10)
Directly maps to the 10 university lab curriculum experiments:
  - EXP 01: Environment, NumPy & Pandas foundations & data exploration
  - EXP 02: Simple Linear Regression (Flow vs Savings)
  - EXP 03: Multiple Linear Regression (Multi-Zone Demand Forecasting)
  - EXP 04: Logistic Regression (Binary Leak/Anomaly Detection)
  - EXP 05: Multiclass Classification (Conservation Mode Recommendation)
  - EXP 06: Neural Network / MLP (Non-linear Dynamic Aeration Control)
  - EXP 07: Support Vector Classifier (SVM text classification of incident logs)
  - EXP 08: Decision Tree (Feature Importance & Explainable Decision Rules)
  - EXP 09: Random Forest Classifier (Robust Anomaly & Severity Prediction)
  - EXP 10: Hierarchical Clustering (Document & Pattern Grouping with Dendrogram)
"""

import os
import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg') # Headless rendering for automated reports/plots
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.neural_network import MLPRegressor
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import AgglomerativeClustering
from scipy.cluster.hierarchy import dendrogram, linkage
from sklearn.metrics import mean_squared_error, r2_score, accuracy_score, classification_report, confusion_matrix

class AquaSenseMLSuite:
    def __init__(self, data_dir=None):
        if data_dir is None:
            self.data_dir = os.path.dirname(os.path.abspath(__file__))
        else:
            self.data_dir = data_dir
            
        self.models_dir = os.path.join(self.data_dir, 'saved_models')
        self.plots_dir = os.path.join(self.data_dir, 'evaluation_plots')
        os.makedirs(self.models_dir, exist_ok=True)
        os.makedirs(self.plots_dir, exist_ok=True)
        
        self.telemetry_path = os.path.join(self.data_dir, 'aquasense_telemetry_60d.csv')
        self.tickets_path = os.path.join(self.data_dir, 'aquasense_incident_tickets.csv')
        
        self.df_telemetry = pd.read_csv(self.telemetry_path)
        self.df_tickets = pd.read_csv(self.tickets_path)
        self.metrics = {}
        
    # =========================================================================
    # EXP 01: Study & Installation, Python/NumPy/Pandas Data Pipeline
    # =========================================================================
    def run_exp01_data_exploration(self):
        print("\n=======================================================")
        print(">>> [EXP 01] Python, NumPy & Pandas Data Pipeline")
        print("=======================================================")
        
        df = self.df_telemetry
        summary = {
            "Total_Records": len(df),
            "Features": list(df.columns),
            "Missing_Values": int(df.isnull().sum().sum()),
            "Mean_OutputFlow": float(np.mean(df['TotalOutputFlow_Lmin'])),
            "Median_OutputFlow": float(np.median(df['TotalOutputFlow_Lmin'])),
            "Max_OutputFlow": float(np.max(df['TotalOutputFlow_Lmin'])),
            "Mean_TankLevel": float(np.mean(df['TankLevel_Pct'])),
            "Total_WaterSaved_L": float(np.sum(df['WaterSaved_L']))
        }
        
        # Save summary chart
        plt.figure(figsize=(10, 4))
        plt.plot(df['Hour'][:72], df['TotalOutputFlow_Lmin'][:72], label='Output Flow (L/min)', color='#00d2ff')
        plt.plot(df['Hour'][:72], df['TankLevel_Pct'][:72] / 10.0, label='Tank Level (scaled /10)', color='#3a7bd5', linestyle='--')
        plt.title('AquaSense Telemetry Snippet (First 72 Hours) - Pandas/NumPy Pipeline')
        plt.xlabel('Hour of Day')
        plt.ylabel('Flow / Scaled Level')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.savefig(os.path.join(self.plots_dir, 'exp01_telemetry_profile.png'), dpi=200, bbox_inches='tight')
        plt.close()
        
        self.metrics['EXP01'] = summary
        print(f"✅ EXP 01 Complete: {summary['Total_Records']} records processed without nulls.")
        return summary

    # =========================================================================
    # EXP 02: Simple Linear Regression (Flow vs Savings)
    # =========================================================================
    def run_exp02_simple_linear_regression(self):
        print("\n=======================================================")
        print(">>> [EXP 02] Simple Linear Regression (Flow vs Water Saved)")
        print("=======================================================")
        
        df = self.df_telemetry
        # X: TotalOutputFlow_Lmin, y: WaterSaved_L
        X = df[['TotalOutputFlow_Lmin']].values
        y = df['WaterSaved_L'].values
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        model = LinearRegression()
        model.fit(X_train, y_train)
        
        y_pred = model.predict(X_test)
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        # Plot regression line
        plt.figure(figsize=(7, 5))
        plt.scatter(X_test, y_test, color='#4facfe', alpha=0.4, label='Actual Data')
        plt.plot(X_test, y_pred, color='#ff0844', linewidth=2, label=f'Fit: y = {model.coef_[0]:.2f}x + {model.intercept_:.2f}')
        plt.title('AquaSense Exp 02: Simple Linear Regression')
        plt.xlabel('Total Output Flow (L/min)')
        plt.ylabel('Water Saved (L)')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.savefig(os.path.join(self.plots_dir, 'exp02_simple_linear_regression.png'), dpi=200, bbox_inches='tight')
        plt.close()
        
        joblib.dump(model, os.path.join(self.models_dir, 'exp02_simple_lr.joblib'))
        
        res = {
            'Slope (m)': float(model.coef_[0]),
            'Intercept (c)': float(model.intercept_),
            'MSE': float(mse),
            'R2_Score': float(r2)
        }
        self.metrics['EXP02'] = res
        print(f"✅ EXP 02 Complete: R² Score = {r2:.4f}, Slope = {model.coef_[0]:.4f}")
        return res

    # =========================================================================
    # EXP 03: Multiple Linear Regression (Multi-Zone Demand Forecasting)
    # =========================================================================
    def run_exp03_multiple_linear_regression(self):
        print("\n=======================================================")
        print(">>> [EXP 03] Multiple Linear Regression (Multi-Zone Demand)")
        print("=======================================================")
        
        df = self.df_telemetry
        features = ['Hour', 'IsWeekend', 'Temperature_C', 'Rainfall_mm', 'KitchenFlow_Lmin', 'BathroomFlow_Lmin', 'GardenFlow_Lmin']
        X = df[features].values
        y = df['DailyConsumption_L'].values
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        model = LinearRegression()
        model.fit(X_train, y_train)
        
        y_pred = model.predict(X_test)
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        # Plot Actual vs Predicted
        plt.figure(figsize=(7, 5))
        plt.scatter(y_test, y_pred, alpha=0.5, color='#00f2fe', edgecolors='k', linewidth=0.5)
        plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2, label='Ideal 1:1 Line')
        plt.title(f'AquaSense Exp 03: Multiple Linear Regression (R² = {r2:.4f})')
        plt.xlabel('Actual Consumption (L)')
        plt.ylabel('Predicted Consumption (L)')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.savefig(os.path.join(self.plots_dir, 'exp03_multiple_linear_regression.png'), dpi=200, bbox_inches='tight')
        plt.close()
        
        joblib.dump(model, os.path.join(self.models_dir, 'exp03_multiple_lr.joblib'))
        
        res = {
            'Features': features,
            'Coefficients': [float(c) for c in model.coef_],
            'Intercept': float(model.intercept_),
            'MSE': float(mse),
            'R2_Score': float(r2)
        }
        self.metrics['EXP03'] = res
        print(f"✅ EXP 03 Complete: R² Score = {r2:.4f}, Features = {len(features)}")
        return res

    # =========================================================================
    # EXP 04: Logistic Regression (Binary Leak/Anomaly Detection)
    # =========================================================================
    def run_exp04_logistic_regression(self):
        print("\n=======================================================")
        print(">>> [EXP 04] Logistic Regression (Binary Leak / Anomaly Detection)")
        print("=======================================================")
        
        df = self.df_telemetry
        features = ['Hour', 'TotalOutputFlow_Lmin', 'TankLevel_Pct', 'KitchenFlow_Lmin', 'BathroomFlow_Lmin', 'GardenFlow_Lmin']
        X = df[features].values
        y = df['IsAnomaly'].values
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
        
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        model = LogisticRegression(class_weight='balanced', max_iter=1000, random_state=42)
        model.fit(X_train_scaled, y_train)
        
        y_pred = model.predict(X_test_scaled)
        acc = accuracy_score(y_test, y_pred)
        cm = confusion_matrix(y_test, y_pred)
        
        joblib.dump(model, os.path.join(self.models_dir, 'exp04_logistic_clf.joblib'))
        joblib.dump(scaler, os.path.join(self.models_dir, 'exp04_scaler.joblib'))
        
        # Plot confusion matrix
        plt.figure(figsize=(5, 4))
        plt.imshow(cm, interpolation='nearest', cmap=plt.cm.Blues)
        plt.title('Exp 04: Logistic Regression Confusion Matrix')
        plt.colorbar()
        ticks = [0, 1]
        plt.xticks(ticks, ['Normal', 'Anomaly'])
        plt.yticks(ticks, ['Normal', 'Anomaly'])
        for i in range(2):
            for j in range(2):
                plt.text(j, i, str(cm[i, j]), horizontalalignment="center", color="white" if cm[i, j] > cm.max()/2 else "black")
        plt.ylabel('True Class')
        plt.xlabel('Predicted Class')
        plt.savefig(os.path.join(self.plots_dir, 'exp04_logistic_confusion_matrix.png'), dpi=200, bbox_inches='tight')
        plt.close()
        
        res = {
            'Accuracy': float(acc),
            'Confusion_Matrix': cm.tolist(),
            'Report': classification_report(y_test, y_pred, output_dict=True)
        }
        self.metrics['EXP04'] = res
        print(f"✅ EXP 04 Complete: Accuracy = {acc:.4f}, Anomaly Detected = {cm[1, 1]} cases")
        return res

    # =========================================================================
    # EXP 05: Multiclass Classification (Conservation Mode Recommendation)
    # =========================================================================
    def run_exp05_multiclass_classification(self):
        print("\n=======================================================")
        print(">>> [EXP 05] Multiclass Classification (Conservation Tier 0-3)")
        print("=======================================================")
        
        df = self.df_telemetry
        features = ['TotalOutputFlow_Lmin', 'TankLevel_Pct', 'KitchenFlow_Lmin', 'BathroomFlow_Lmin', 'GardenFlow_Lmin']
        X = df[features].values
        y = df['ConservationTier'].values
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
        
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        model = LogisticRegression(multi_class='multinomial', solver='lbfgs', max_iter=1000, random_state=42)
        model.fit(X_train_scaled, y_train)
        
        y_pred = model.predict(X_test_scaled)
        acc = accuracy_score(y_test, y_pred)
        
        joblib.dump(model, os.path.join(self.models_dir, 'exp05_multiclass_clf.joblib'))
        joblib.dump(scaler, os.path.join(self.models_dir, 'exp05_scaler.joblib'))
        
        res = {
            'Accuracy': float(acc),
            'Classes': [0, 1, 2, 3],
            'Class_Names': ['Optimal', 'Moderate Aeration', 'Aggressive Conservation', 'Emergency Shutdown'],
            'Report': classification_report(y_test, y_pred, output_dict=True)
        }
        self.metrics['EXP05'] = res
        print(f"✅ EXP 05 Complete: Multiclass Accuracy = {acc:.4f}")
        return res

    # =========================================================================
    # EXP 06: Neural Network (Dynamic Aeration Regulator)
    # =========================================================================
    def run_exp06_neural_network(self):
        print("\n=======================================================")
        print(">>> [EXP 06] Neural Network / MLP (Dynamic Aeration Regulator)")
        print("=======================================================")
        
        df = self.df_telemetry
        features = ['TankLevel_Pct', 'TotalOutputFlow_Lmin', 'Hour', 'Temperature_C']
        X = df[features].values
        y = df['AerationLevel_Pct'].values
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Multi-Layer Perceptron Regressor (Input -> 32 -> 16 -> Output)
        mlp = MLPRegressor(hidden_layer_sizes=(32, 16), activation='relu', max_iter=1000, random_state=42)
        mlp.fit(X_train_scaled, y_train)
        
        y_pred = mlp.predict(X_test_scaled)
        r2 = r2_score(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        
        # Plot Loss Curve
        plt.figure(figsize=(6, 4))
        plt.plot(mlp.loss_curve_, color='#667eea', lw=2)
        plt.title('Exp 06: Neural Network (MLP) Loss Convergence')
        plt.xlabel('Iterations')
        plt.ylabel('Loss')
        plt.grid(True, alpha=0.3)
        plt.savefig(os.path.join(self.plots_dir, 'exp06_neural_network_loss.png'), dpi=200, bbox_inches='tight')
        plt.close()
        
        joblib.dump(mlp, os.path.join(self.models_dir, 'exp06_neural_network.joblib'))
        joblib.dump(scaler, os.path.join(self.models_dir, 'exp06_scaler.joblib'))
        
        res = {
            'Architecture': 'MLP(4 -> 32 -> 16 -> 1)',
            'R2_Score': float(r2),
            'MSE': float(mse),
            'Iterations': mlp.n_iter_
        }
        self.metrics['EXP06'] = res
        print(f"✅ EXP 06 Complete: Neural Network R² = {r2:.4f}, Converged in {mlp.n_iter_} epochs")
        return res

    # =========================================================================
    # EXP 07: Support Vector Classifier (SVM Text Classification of Support Logs)
    # =========================================================================
    def run_exp07_support_vector_classifier(self):
        print("\n=======================================================")
        print(">>> [EXP 07] Support Vector Classifier (SVM for Incident Tickets)")
        print("=======================================================")
        
        # Additional augmented training samples for realistic consumer and facility phrasing
        extra_tickets = [
            # Equipment faults (intermittent flow, sounds, stoppages, motor/valve issues)
            ("slow and sometimes stops and then makes sound and rattling noise", "EQUIPMENT_FAULT"),
            ("tap is very slow sometimes stops completely and makes loud buzzing sound", "EQUIPMENT_FAULT"),
            ("water runs slow then stops and then makes humming noise in the pipe", "EQUIPMENT_FAULT"),
            ("pipes make loud hammering noise when tap is opened and flow is slow", "EQUIPMENT_FAULT"),
            ("solenoid valve clicking repeatedly and water supply cuts out intermittently", "EQUIPMENT_FAULT"),
            ("motor vibrating excessively, whistling sound from aerator nozzle", "EQUIPMENT_FAULT"),
            ("flow rate drops suddenly to zero and valve actuator is unresponsive", "EQUIPMENT_FAULT"),
            ("ultrasonic water sensor error showing wrong tank capacity percentage", "EQUIPMENT_FAULT"),
            ("pump is making strange screeching noise and water flow is sluggish", "EQUIPMENT_FAULT"),
            ("aerator clogged with white calcification limescale, water spraying sideways", "EQUIPMENT_FAULT"),

            # Water Quality issues (dirty, smelling, discoloration, odor)
            ("dirty and slow smelling foul murky water from tap", "WATER_QUALITY"),
            ("dirty and foul smelling water coming from bathroom shower", "WATER_QUALITY"),
            ("water smells like rotten eggs sulfur and appears turbid yellow", "WATER_QUALITY"),
            ("brown rusty sediment and bad odor in kitchen sink supply", "WATER_QUALITY"),
            ("water is muddy, dark and has foul sewage smell", "WATER_QUALITY"),
            ("cloudy tap water with chemical chlorine odor and dirty residue", "WATER_QUALITY"),
            ("unpleasant stagnant smell and brownish tint in drinking water line", "WATER_QUALITY"),
            ("dirty contaminated water coming out of all building taps", "WATER_QUALITY"),

            # Leaks (continuous slow flow, dripping, seepage)
            ("water dripping slowly from washbasin joint connector under sink", "LEAK"),
            ("persistent creeping leak behind bathroom tile wall with wet damp spot", "LEAK"),
            ("meter slowly turning when all taps are closed tight at night", "LEAK"),
            ("small continuous trickle from flush cistern into toilet bowl", "LEAK"),
            ("garden drip hose punctured, water pooling under the shrubs", "LEAK"),
            ("water seepage visible near inlet gate valve connection", "LEAK"),

            # Anomaly / Pipe Bursts (catastrophic pressure drop, surge, rupture)
            ("massive pipe burst in main feeder line, water flooding road", "ANOMALY"),
            ("sudden dramatic pressure drop, tank emptied within thirty minutes", "ANOMALY"),
            ("huge water volume surge detected with zero authorized usage", "ANOMALY"),
            ("main supply header fractured, emergency water cutoff needed", "ANOMALY"),

            # Optimization & Inquiries
            ("recommend optimal aeration setting for morning kitchen usage", "OPTIMIZATION"),
            ("how to configure flow throttle to save maximum water during drought", "OPTIMIZATION"),
            ("request analysis of monthly consumption trends to lower water bill", "OPTIMIZATION")
        ]

        df = self.df_tickets
        df_extra = pd.DataFrame(extra_tickets, columns=['Description', 'Category'])
        combined_df = pd.concat([df[['Description', 'Category']], df_extra], ignore_index=True)

        X_text = combined_df['Description'].values
        y = combined_df['Category'].values
        
        X_train, X_test, y_train, y_test = train_test_split(X_text, y, test_size=0.2, random_state=42, stratify=y)
        
        # Sublinear TF-IDF scaling with uni- and bi-grams, lowercasing and punctuation stripping
        tfidf = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=1)
        X_train_tfidf = tfidf.fit_transform(X_train)
        X_test_tfidf = tfidf.transform(X_test)
        
        # Linear SVM with balanced class weights and calibrated probability estimates
        svm = SVC(kernel='linear', C=1.5, probability=True, class_weight='balanced', random_state=42)
        svm.fit(X_train_tfidf, y_train)
        
        y_pred = svm.predict(X_test_tfidf)
        acc = accuracy_score(y_test, y_pred)
        
        joblib.dump(svm, os.path.join(self.models_dir, 'exp07_svc_text_clf.joblib'))
        joblib.dump(tfidf, os.path.join(self.models_dir, 'exp07_tfidf_vectorizer.joblib'))
        
        res = {
            'Accuracy': float(acc),
            'Vocabulary_Size': len(tfidf.vocabulary_),
            'Report': classification_report(y_test, y_pred, output_dict=True)
        }
        self.metrics['EXP07'] = res
        print(f"✅ EXP 07 Complete: SVM Classification Accuracy = {acc:.4f} across {len(set(y))} categories")
        return res

    # =========================================================================
    # EXP 08: Decision Tree (Feature Importance & Explainable Water Governance)
    # =========================================================================
    def run_exp08_decision_tree(self):
        print("\n=======================================================")
        print(">>> [EXP 08] Decision Tree (Feature Importance Analysis)")
        print("=======================================================")
        
        df = self.df_telemetry
        features = ['Hour', 'Temperature_C', 'Rainfall_mm', 'TotalOutputFlow_Lmin', 'TankLevel_Pct', 'KitchenFlow_Lmin', 'BathroomFlow_Lmin', 'GardenFlow_Lmin']
        X = df[features].values
        y = df['ConservationTier'].values
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
        
        dt = DecisionTreeClassifier(criterion='gini', max_depth=5, random_state=42)
        dt.fit(X_train, y_train)
        
        y_pred = dt.predict(X_test)
        acc = accuracy_score(y_test, y_pred)
        
        importances = dt.feature_importances_
        feature_importance_dict = {f: float(imp) for f, imp in zip(features, importances)}
        
        # Plot Feature Importance Bar Chart
        plt.figure(figsize=(8, 4))
        sorted_idx = np.argsort(importances)
        plt.barh(range(len(sorted_idx)), importances[sorted_idx], color='#764ba2', align='center')
        plt.yticks(range(len(sorted_idx)), [features[i] for i in sorted_idx])
        plt.title('Exp 08: Decision Tree Feature Importance for Conservation Mode')
        plt.xlabel('Relative Importance (Gini)')
        plt.grid(True, alpha=0.3)
        plt.savefig(os.path.join(self.plots_dir, 'exp08_decision_tree_feature_importance.png'), dpi=200, bbox_inches='tight')
        plt.close()
        
        joblib.dump(dt, os.path.join(self.models_dir, 'exp08_decision_tree.joblib'))
        
        tree_rules = export_text(dt, feature_names=features, max_depth=3)
        
        res = {
            'Accuracy': float(acc),
            'Feature_Importances': feature_importance_dict,
            'Top_Feature': features[np.argmax(importances)],
            'Rules_Snippet': tree_rules
        }
        self.metrics['EXP08'] = res
        print(f"✅ EXP 08 Complete: Decision Tree Accuracy = {acc:.4f}, Top Feature = {features[np.argmax(importances)]}")
        return res

    # =========================================================================
    # EXP 09: Random Forest Classifier (Robust Ensemble Anomaly & Action Classifier)
    # =========================================================================
    def run_exp09_random_forest(self):
        print("\n=======================================================")
        print(">>> [EXP 09] Random Forest Classifier (Ensemble Pipe Burst & Leak Detection)")
        print("=======================================================")
        
        df = self.df_telemetry
        features = ['Hour', 'Temperature_C', 'Rainfall_mm', 'MainInputFlow_Lmin', 'TotalOutputFlow_Lmin', 'TankLevel_Pct', 'KitchenFlow_Lmin', 'BathroomFlow_Lmin', 'GardenFlow_Lmin']
        X = df[features].values
        y = df['AnomalyType'].values
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
        
        rf = RandomForestClassifier(n_estimators=100, max_depth=8, class_weight='balanced', random_state=42)
        rf.fit(X_train, y_train)
        
        y_pred = rf.predict(X_test)
        acc = accuracy_score(y_test, y_pred)
        
        joblib.dump(rf, os.path.join(self.models_dir, 'exp09_random_forest.joblib'))
        
        res = {
            'Accuracy': float(acc),
            'Classes': list(rf.classes_),
            'Report': classification_report(y_test, y_pred, output_dict=True)
        }
        self.metrics['EXP09'] = res
        print(f"✅ EXP 09 Complete: Random Forest Accuracy = {acc:.4f} across anomaly classes {rf.classes_}")
        return res

    # =========================================================================
    # EXP 10: Hierarchical Clustering (Document & Incident Dendrogram)
    # =========================================================================
    def run_exp10_hierarchical_clustering(self):
        print("\n=======================================================")
        print(">>> [EXP 10] Hierarchical Document Clustering & Dendrogram")
        print("=======================================================")
        
        # Select representative distinct descriptions from tickets
        descriptions = list(self.df_tickets['Description'].drop_duplicates())[:20]
        
        tfidf = TfidfVectorizer(max_features=50, stop_words='english')
        X_dense = tfidf.fit_transform(descriptions).toarray()
        
        # Linkage Matrix (Ward's method)
        Z = linkage(X_dense, method='ward')
        
        # Truncate labels for clear plotting
        short_labels = [d[:35] + '...' if len(d) > 35 else d for d in descriptions]
        
        plt.figure(figsize=(10, 6))
        dendrogram(
            Z,
            labels=short_labels,
            orientation='left',
            leaf_font_size=9
        )
        plt.title('AquaSense Exp 10: Hierarchical Document Clustering Dendrogram (Ward Linkage)')
        plt.xlabel('Cluster Euclidean Distance')
        plt.ylabel('Incident Ticket Snippets')
        plt.tight_layout()
        plt.savefig(os.path.join(self.plots_dir, 'exp10_hierarchical_dendrogram.png'), dpi=200, bbox_inches='tight')
        plt.close()
        
        clusterer = AgglomerativeClustering(n_clusters=4, linkage='ward')
        cluster_labels = clusterer.fit_predict(X_dense)
        
        cluster_summary = {}
        for c_id in range(4):
            docs_in_c = [descriptions[i] for i in range(len(descriptions)) if cluster_labels[i] == c_id]
            cluster_summary[f"Cluster_{c_id}"] = docs_in_c[:3]
            
        joblib.dump(clusterer, os.path.join(self.models_dir, 'exp10_hierarchical_clustering.joblib'))
        
        res = {
            'Num_Clusters': 4,
            'Documents_Analyzed': len(descriptions),
            'Clusters': cluster_summary
        }
        self.metrics['EXP10'] = res
        print(f"✅ EXP 10 Complete: Hierarchical clustering generated dendrogram across {len(descriptions)} documents.")
        return res

    def run_all(self):
        print("🚀 Executing Full AquaSense Machine Learning Mini Project Curriculum (EXP 01 -> EXP 10)...")
        self.run_exp01_data_exploration()
        self.run_exp02_simple_linear_regression()
        self.run_exp03_multiple_linear_regression()
        self.run_exp04_logistic_regression()
        self.run_exp05_multiclass_classification()
        self.run_exp06_neural_network()
        self.run_exp07_support_vector_classifier()
        self.run_exp08_decision_tree()
        self.run_exp09_random_forest()
        self.run_exp10_hierarchical_clustering()
        
        # Save metrics json
        import json
        with open(os.path.join(self.data_dir, 'experiment_results.json'), 'w') as f:
            json.dump(self.metrics, f, indent=4)
            
        print("\n🎉 ALL 10 EXPERIMENTS COMPLETED SUCCESSFULLY!")
        print(f"📊 Results and metrics logged to: {os.path.join(self.data_dir, 'experiment_results.json')}")
        print(f"🖼️ Evaluation plots saved to: {self.plots_dir}")

if __name__ == '__main__':
    suite = AquaSenseMLSuite()
    suite.run_all()
