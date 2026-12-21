"""
AquaSense ML Inference Engine
Loads all trained experiment models and exposes a unified, production-ready
interface for generating smart suggestions, leak detections, demand forecasts,
dynamic aeration recommendations, and incident triage.
"""

import os
import joblib
import numpy as np

class AquaSenseInferenceEngine:
    def __init__(self, models_dir=None):
        if models_dir is None:
            models_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'saved_models')
        self.models_dir = models_dir
        
        self.models = {}
        self.load_models()
        
    def load_models(self):
        try:
            self.models['exp02_simple_lr'] = joblib.load(os.path.join(self.models_dir, 'exp02_simple_lr.joblib'))
            self.models['exp03_multiple_lr'] = joblib.load(os.path.join(self.models_dir, 'exp03_multiple_lr.joblib'))
            self.models['exp04_logistic'] = joblib.load(os.path.join(self.models_dir, 'exp04_logistic_clf.joblib'))
            self.models['exp04_scaler'] = joblib.load(os.path.join(self.models_dir, 'exp04_scaler.joblib'))
            self.models['exp05_multiclass'] = joblib.load(os.path.join(self.models_dir, 'exp05_multiclass_clf.joblib'))
            self.models['exp05_scaler'] = joblib.load(os.path.join(self.models_dir, 'exp05_scaler.joblib'))
            self.models['exp06_neural_net'] = joblib.load(os.path.join(self.models_dir, 'exp06_neural_network.joblib'))
            self.models['exp06_scaler'] = joblib.load(os.path.join(self.models_dir, 'exp06_scaler.joblib'))
            self.models['exp07_svc'] = joblib.load(os.path.join(self.models_dir, 'exp07_svc_text_clf.joblib'))
            self.models['exp07_tfidf'] = joblib.load(os.path.join(self.models_dir, 'exp07_tfidf_vectorizer.joblib'))
            self.models['exp08_dt'] = joblib.load(os.path.join(self.models_dir, 'exp08_decision_tree.joblib'))
            self.models['exp09_rf'] = joblib.load(os.path.join(self.models_dir, 'exp09_random_forest.joblib'))
            print("✅ All AquaSense ML models loaded successfully.")
        except Exception as e:
            print(f"⚠️ Error loading ML models: {e}")

    def predict_smart_suggestions(self, telemetry_data):
        """
        Takes real-time telemetry from AquaSense backend or simulator and produces
        comprehensive ML-driven predictions and smart suggestions.
        """
        total_out = float(telemetry_data.get('total_output_flow', 0.0))
        tank_level = float(telemetry_data.get('tank_level', 80.0))
        main_in = float(telemetry_data.get('main_input_flow', 0.0))
        hour = int(telemetry_data.get('hour', 12))
        temp = float(telemetry_data.get('temperature', 28.0))
        rainfall = float(telemetry_data.get('rainfall', 0.0))
        is_weekend = int(telemetry_data.get('is_weekend', 0))
        
        areas = telemetry_data.get('areas', {})
        k_flow = float(areas.get('kitchen', {}).get('flow_rate', 0.0))
        b_flow = float(areas.get('bathroom', {}).get('flow_rate', 0.0))
        g_flow = float(areas.get('garden', {}).get('flow_rate', 0.0))
        
        suggestions = []
        alerts = []
        
        # 1. EXP 02: Simple Linear Regression - Water Saved Estimate
        exp02_saved_est = float(self.models['exp02_simple_lr'].predict([[total_out]])[0])
        exp02_saved_est = max(0.0, exp02_saved_est)
        
        # 2. EXP 03: Multiple Linear Regression - Total Daily Demand Forecast
        # Features: ['Hour', 'IsWeekend', 'Temperature_C', 'Rainfall_mm', 'KitchenFlow_Lmin', 'BathroomFlow_Lmin', 'GardenFlow_Lmin']
        exp03_features = np.array([[hour, is_weekend, temp, rainfall, k_flow, b_flow, g_flow]])
        forecasted_consumption = float(self.models['exp03_multiple_lr'].predict(exp03_features)[0])
        forecasted_consumption = max(0.0, forecasted_consumption)
        
        # 3. EXP 04: Logistic Regression - Anomaly Probability
        # Features: ['Hour', 'TotalOutputFlow_Lmin', 'TankLevel_Pct', 'KitchenFlow_Lmin', 'BathroomFlow_Lmin', 'GardenFlow_Lmin']
        exp04_raw = np.array([[hour, total_out, tank_level, k_flow, b_flow, g_flow]])
        exp04_scaled = self.models['exp04_scaler'].transform(exp04_raw)
        anomaly_prob = float(self.models['exp04_logistic'].predict_proba(exp04_scaled)[0][1])
        is_anomaly = anomaly_prob > 0.5
        
        # 4. EXP 05: Multiclass Conservation Mode
        # Features: ['TotalOutputFlow_Lmin', 'TankLevel_Pct', 'KitchenFlow_Lmin', 'BathroomFlow_Lmin', 'GardenFlow_Lmin']
        exp05_raw = np.array([[total_out, tank_level, k_flow, b_flow, g_flow]])
        exp05_scaled = self.models['exp05_scaler'].transform(exp05_raw)
        conservation_tier = int(self.models['exp05_multiclass'].predict(exp05_scaled)[0])
        tier_names = {
            0: "OPTIMAL (Normal Operation)",
            1: "MODERATE CONSERVATION (15-40% Aeration)",
            2: "AGGRESSIVE CONSERVATION (70%+ Aeration)",
            3: "EMERGENCY SHUTDOWN (Immediate Mitigation Required)"
        }
        conservation_label = tier_names.get(conservation_tier, "OPTIMAL")
        
        # 5. EXP 06: Neural Network - Dynamic Aeration Level %
        # Features: ['TankLevel_Pct', 'TotalOutputFlow_Lmin', 'Hour', 'Temperature_C']
        exp06_raw = np.array([[tank_level, total_out, hour, temp]])
        exp06_scaled = self.models['exp06_scaler'].transform(exp06_raw)
        neural_aeration = float(self.models['exp06_neural_net'].predict(exp06_scaled)[0])
        neural_aeration = max(0, min(100, int(round(neural_aeration))))
        
        # 6. EXP 09: Random Forest - Anomaly Diagnosis
        # Features: ['Hour', 'Temperature_C', 'Rainfall_mm', 'MainInputFlow_Lmin', 'TotalOutputFlow_Lmin', 'TankLevel_Pct', 'KitchenFlow_Lmin', 'BathroomFlow_Lmin', 'GardenFlow_Lmin']
        exp09_raw = np.array([[hour, temp, rainfall, main_in, total_out, tank_level, k_flow, b_flow, g_flow]])
        rf_diagnosis = str(self.models['exp09_rf'].predict(exp09_raw)[0])
        
        # Construct Smart Suggestions & Explanations
        if rf_diagnosis == "PIPE_BURST" or conservation_tier == 3:
            alerts.append(f"🚨 CRITICAL ALERT: Random Forest & Tier-3 detected catastrophic flow spike ({total_out:.1f} L/min). Auto-actuating emergency shutoff.")
            suggestions.append("Immediate Action: Isolate bathroom and main utility line valves to prevent severe flooding.")
        elif rf_diagnosis in ["LEAKAGE", "NIGHT_ANOMALY"] or is_anomaly:
            alerts.append(f"⚠️ LEAK DETECTED: Logistic model ({anomaly_prob*100:.1f}% confidence) flagged persistent creeping flow ({rf_diagnosis}).")
            suggestions.append("Inspection Needed: Inspect kitchen faucet washers and garden drip line connectors for seepage.")
            
        if tank_level < 25.0:
            suggestions.append(f"Tank Reserve Alert: Current storage is {tank_level:.1f}%. Neural network commands {neural_aeration}% aeration to throttle discharge.")
        elif total_out > 12.0:
            suggestions.append(f"Peak Demand Throttling: High multi-zone flow ({total_out:.1f} L/min). Recommend {neural_aeration}% aeration to conserve {exp02_saved_est:.1f} L/hr.")
        else:
            suggestions.append(f"System Optimized: Water consumption is balanced. Forecasted hourly demand: {forecasted_consumption:.1f} L.")

        return {
            "ml_status": "ACTIVE",
            "anomaly_detected": is_anomaly or (rf_diagnosis != "NORMAL"),
            "anomaly_probability": round(anomaly_prob, 3),
            "anomaly_diagnosis": rf_diagnosis,
            "conservation_tier": conservation_tier,
            "conservation_label": conservation_label,
            "recommended_aeration_pct": neural_aeration,
            "estimated_water_saved_l": round(exp02_saved_est, 1),
            "forecasted_hourly_demand_l": round(forecasted_consumption, 1),
            "smart_suggestions": suggestions,
            "ml_alerts": alerts
        }

    def triage_incident_ticket(self, description_text):
        """
        EXP 07 (SVM) & EXP 10 (TF-IDF): Classify text reports into
        LEAK, ANOMALY, EQUIPMENT_FAULT, or OPTIMIZATION.
        """
        tfidf_vec = self.models['exp07_tfidf'].transform([description_text])
        predicted_cat = str(self.models['exp07_svc'].predict(tfidf_vec)[0])
        probs = self.models['exp07_svc'].predict_proba(tfidf_vec)[0]
        confidence = float(np.max(probs))
        
        return {
            "category": predicted_cat,
            "confidence": round(confidence, 3),
            "description": description_text
        }

if __name__ == '__main__':
    engine = AquaSenseInferenceEngine()
    test_telemetry = {
        'total_output_flow': 24.5,
        'tank_level': 18.2,
        'main_input_flow': 0.0,
        'hour': 8,
        'temperature': 27.5,
        'rainfall': 0.0,
        'is_weekend': 0,
        'areas': {
            'kitchen': {'flow_rate': 3.2},
            'bathroom': {'flow_rate': 21.3},
            'garden': {'flow_rate': 0.0}
        }
    }
    print("\n--- Test Telemetry Inference ---")
    results = engine.predict_smart_suggestions(test_telemetry)
    for k, v in results.items():
        print(f"{k}: {v}")
        
    print("\n--- Test Incident Triage (EXP 07 SVM) ---")
    ticket_test = engine.triage_incident_ticket("Continuous water dripping from pipe joint under bathroom washbasin.")
    print(ticket_test)
