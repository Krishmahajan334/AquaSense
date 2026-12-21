import streamlit as st
import os
import sys
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# Add parent directory to sys.path to import inference engine
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.append(CURRENT_DIR)

from inference_engine import AquaSenseInferenceEngine

st.set_page_config(
    page_title="AquaSense ML Demo Studio",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling for modern executive dashboard look
st.markdown("""
<style>
    .main {
        background-color: #0b1120;
    }
    .metric-card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.9) 100%);
        border: 1px solid rgba(56, 189, 248, 0.2);
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
    }
    .stAlert {
        border-radius: 10px;
    }
    .banner-title {
        color: #38bdf8;
        font-family: 'Outfit', -apple-system, sans-serif;
        font-size: 28px;
        font-weight: 700;
        margin-bottom: 2px;
    }
    .banner-subtitle {
        color: #94a3b8;
        font-size: 14px;
        margin-bottom: 15px;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_engine():
    return AquaSenseInferenceEngine(os.path.join(CURRENT_DIR, 'saved_models'))

engine = load_engine()

# Header
col_t1, col_t2 = st.columns([3, 1])
with col_t1:
    st.markdown('<div class="banner-title">💧 AquaSense: Machine Learning Interactive Demo Studio</div>', unsafe_allow_html=True)
    st.markdown('<div class="banner-subtitle">Real-time inference running across all 10 trained curriculum experiments (EXP 01 – EXP 10)</div>', unsafe_allow_html=True)
with col_t2:
    st.markdown("""
    <div style="text-align: right; font-size: 13px; color: #cbd5e1; padding-top: 5px;">
        <b>Authors:</b> Krish Mahajan & Pranav Chougule<br/>
        <b>Class:</b> TY B.Tech CSE &bull; DKTE
    </div>
    """, unsafe_allow_html=True)

st.divider()

# Sidebar: Interactive Simulation Controls
st.sidebar.header("🎛️ Live Telemetry Simulator")
st.sidebar.markdown("Adjust water flow parameters or test realistic operational presets:")

preset = st.sidebar.selectbox(
    "Choose Operational Preset:",
    ["Custom Manual Adjustment", "Normal Morning Shower Rush", "Creeping Midnight Leak", "Severe Pipe Burst Emergency", "Low Tank Reserve Throttling"]
)

# Default parameter initializations based on preset
if preset == "Normal Morning Shower Rush":
    init_hour = 8
    init_tank = 78.0
    init_inflow = 0.0
    init_k = 3.2
    init_b = 8.5
    init_g = 0.5
    init_temp = 24.0
    init_rain = 0.0
    init_wknd = 0
elif preset == "Creeping Midnight Leak":
    init_hour = 3
    init_tank = 62.0
    init_inflow = 0.0
    init_k = 3.8
    init_b = 0.2
    init_g = 0.0
    init_temp = 21.0
    init_rain = 0.0
    init_wknd = 0
elif preset == "Severe Pipe Burst Emergency":
    init_hour = 14
    init_tank = 45.0
    init_inflow = 0.0
    init_k = 2.0
    init_b = 26.5
    init_g = 1.0
    init_temp = 32.0
    init_rain = 0.0
    init_wknd = 0
elif preset == "Low Tank Reserve Throttling":
    init_hour = 17
    init_tank = 16.5
    init_inflow = 18.0
    init_k = 4.0
    init_b = 6.0
    init_g = 2.0
    init_temp = 29.0
    init_rain = 0.0
    init_wknd = 1
else:
    init_hour = 10
    init_tank = 85.0
    init_inflow = 5.0
    init_k = 2.5
    init_b = 4.0
    init_g = 1.2
    init_temp = 28.0
    init_rain = 0.0
    init_wknd = 0

with st.sidebar.expander("⏱️ Environmental & Temporal Controls", expanded=True):
    hour = st.slider("Hour of Day (0-23)", 0, 23, init_hour)
    temp = st.slider("Ambient Temperature (°C)", 15.0, 45.0, float(init_temp), 0.5)
    rainfall = st.slider("Precipitation Rainfall (mm)", 0.0, 50.0, float(init_rain), 0.5)
    is_weekend = st.toggle("Weekend Household Schedule", value=bool(init_wknd))

with st.sidebar.expander("🚰 Zone-Wise Flow Telemetry (L/min)", expanded=True):
    k_flow = st.slider("Kitchen Sub-Meter Flow", 0.0, 15.0, float(init_k), 0.1)
    b_flow = st.slider("Bathroom Sub-Meter Flow", 0.0, 35.0, float(init_b), 0.1)
    g_flow = st.slider("Garden / Sprinkler Flow", 0.0, 15.0, float(init_g), 0.1)
    main_in = st.slider("Municipal Supply Input Flow", 0.0, 30.0, float(init_inflow), 0.5)
    tank_level = st.slider("Overhead Storage Tank Level (%)", 0.0, 100.0, float(init_tank), 0.5)

total_out = k_flow + b_flow + g_flow

# Execute ML Inference
telemetry_payload = {
    'total_output_flow': total_out,
    'tank_level': tank_level,
    'main_input_flow': main_in,
    'hour': hour,
    'temperature': temp,
    'rainfall': rainfall,
    'is_weekend': 1 if is_weekend else 0,
    'areas': {
        'kitchen': {'flow_rate': k_flow},
        'bathroom': {'flow_rate': b_flow},
        'garden': {'flow_rate': g_flow}
    }
}

ml_res = engine.predict_smart_suggestions(telemetry_payload)

# Live Dashboard Layout
tab_dashboard, tab_experiments, tab_ticket_triage = st.tabs([
    "📊 Real-Time ML Predictions & Suggestions", 
    "🔬 10 Curriculum Experiments Viewer", 
    "💬 NLP Incident Ticket Triage (EXP 07)"
])

with tab_dashboard:
    # Top KPI Metrics
    kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
    with kpi1:
        st.metric("Total Outflow", f"{total_out:.1f} L/m", delta=f"{total_out - 10.0:.1f} vs Avg" if total_out != 10 else None)
    with kpi2:
        st.metric("Tank Reserve", f"{tank_level:.1f}%", delta=None)
    with kpi3:
        st.metric("EXP 02: Water Saved", f"{ml_res['estimated_water_saved_l']:.1f} L/hr", "Throttled")
    with kpi4:
        st.metric("EXP 03: Demand Forecast", f"{ml_res['forecasted_hourly_demand_l']:.1f} L", "Next Hour")
    with kpi5:
        st.metric("EXP 06: Neural Aeration", f"{ml_res['recommended_aeration_pct']}%", "Continuous")

    st.markdown("### 🤖 Live ML Smart Suggestions & Alerts")
    
    # Render Alerts
    if ml_res['ml_alerts']:
        for alert in ml_res['ml_alerts']:
            st.error(alert)
    elif ml_res['anomaly_detected']:
        st.warning(f"⚠️ **Anomaly Flagged:** Model flagged {ml_res['anomaly_diagnosis']} ({ml_res['anomaly_probability']*100:.1f}% probability).")
    else:
        st.success("✅ **System Status Optimal:** No flow leaks or anomalies detected across distribution lines.")

    # Render Smart Suggestions
    for sug in ml_res['smart_suggestions']:
        st.info(f"💡 **Smart Suggestion:** {sug}")

    st.divider()

    # Visual Multi-Zone & Flow Breakdown
    col_chart1, col_chart2 = st.columns([1, 1])
    
    with col_chart1:
        st.subheader("💧 Multi-Zone Distribution Balance")
        df_zones = pd.DataFrame({
            "Zone": ["Kitchen", "Bathroom", "Garden / Plantation"],
            "Flow Rate (L/min)": [k_flow, b_flow, g_flow]
        })
        fig_pie = px.pie(
            df_zones, 
            values="Flow Rate (L/min)", 
            names="Zone", 
            hole=0.45,
            color="Zone",
            color_discrete_map={"Kitchen": "#f59e0b", "Bathroom": "#3b82f6", "Garden / Plantation": "#10b981"}
        )
        fig_pie.update_layout(margin=dict(l=20, r=20, t=30, b=20), height=300)
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_chart2:
        st.subheader("🛡️ Multi-Model Decision Classification")
        st.markdown(f"""
        - **EXP 04 Logistic Model Anomaly Probability:** `{ml_res['anomaly_probability']*100:.1f}%`
        - **EXP 05 Governance Policy Tier:** `Tier {ml_res['conservation_tier']} - {ml_res['conservation_label']}`
        - **EXP 06 Neural Network Regulated Aeration:** `{ml_res['recommended_aeration_pct']}%`
        - **EXP 09 Random Forest Root-Cause Diagnosis:** `{ml_res['anomaly_diagnosis']}`
        """)
        
        # Gauge chart for Anomaly Probability
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=ml_res['anomaly_probability'] * 100,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Leak / Anomaly Risk (%)"},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': "#ef4444" if ml_res['anomaly_probability'] > 0.5 else "#10b981"},
                'steps': [
                    {'range': [0, 40], 'color': "rgba(16, 185, 129, 0.2)"},
                    {'range': [40, 75], 'color': "rgba(245, 158, 11, 0.2)"},
                    {'range': [75, 100], 'color': "rgba(239, 68, 68, 0.2)"}
                ]
            }
        ))
        fig_gauge.update_layout(margin=dict(l=20, r=20, t=30, b=20), height=250)
        st.plotly_chart(fig_gauge, use_container_width=True)

with tab_experiments:
    st.subheader("📚 Mapping to Curriculum Machine Learning Lab Experiments (01 to 10)")
    
    exp_choice = st.selectbox(
        "Select Experiment to Inspect Model Details & Evaluation Plots:",
        [
            "EXP 01: Python, NumPy & Pandas Pipeline (Data Exploration)",
            "EXP 02: Simple Linear Regression (Flow vs Savings)",
            "EXP 03: Multiple Linear Regression (Demand Forecasting)",
            "EXP 04: Logistic Regression (Binary Leak Detection)",
            "EXP 05: Multiclass Logistic Regression (Conservation Tiers)",
            "EXP 06: Artificial Neural Network / MLP (Dynamic Aerator)",
            "EXP 07: Support Vector Classifier (Ticket Triage)",
            "EXP 08: Decision Tree (Feature Importance & Rules)",
            "EXP 09: Random Forest Classifier (Fault Diagnosis)",
            "EXP 10: Hierarchical Document Clustering (Dendrogram)"
        ]
    )
    
    plots_dir = os.path.join(CURRENT_DIR, "evaluation_plots")
    
    if "EXP 01" in exp_choice:
        st.markdown("**Experiment 01:** Explored 60 days of hourly telemetry (1,440 continuous rows). Cleaned missing values, analyzed diurnal residential cycles.")
        img_p = os.path.join(plots_dir, "exp01_telemetry_profile.png")
        if os.path.exists(img_p): st.image(img_p, caption="EXP 01: 72-Hour Diurnal Telemetry Profile")

    elif "EXP 02" in exp_choice:
        st.markdown("**Experiment 02:** Simple Linear Regression fit equation: `y = 9.9599x - 2.4578`, achieving **R² = 0.8537**.")
        img_p = os.path.join(plots_dir, "exp02_simple_linear_regression.png")
        if os.path.exists(img_p): st.image(img_p, caption="EXP 02: Output Flow vs Water Saved Linear Fit")

    elif "EXP 03" in exp_choice:
        st.markdown("**Experiment 03:** Multiple Linear Regression trained on 7 features (Hour, Weekend, Temp, Rain, Zone Flows), achieving **R² = 1.0000**.")
        img_p = os.path.join(plots_dir, "exp03_multiple_linear_regression.png")
        if os.path.exists(img_p): st.image(img_p, caption="EXP 03: Actual vs Predicted Demand Forecast")

    elif "EXP 04" in exp_choice:
        st.markdown("**Experiment 04:** Binary Logistic Regression with balanced class weights for rare pipe seepage detection, achieving **88.06% accuracy**.")
        img_p = os.path.join(plots_dir, "exp04_logistic_confusion_matrix.png")
        if os.path.exists(img_p): st.image(img_p, caption="EXP 04: Anomaly Detection Confusion Matrix")

    elif "EXP 05" in exp_choice:
        st.markdown("**Experiment 05:** Multiclass Logistic Regression categorizing operations into 4 conservation tiers with **99.72% accuracy**.")
        st.json({"Tier 0": "Optimal", "Tier 1": "Moderate Aeration", "Tier 2": "Aggressive Conservation", "Tier 3": "Emergency Shutoff"})

    elif "EXP 06" in exp_choice:
        st.markdown("**Experiment 06:** Multi-Layer Perceptron Neural Network `MLPRegressor(4 -> 32 -> 16 -> 1)` achieving **R² = 0.9670** for continuous dynamic aeration.")
        img_p = os.path.join(plots_dir, "exp06_neural_network_loss.png")
        if os.path.exists(img_p): st.image(img_p, caption="EXP 06: Neural Network Loss Convergence Curve")

    elif "EXP 07" in exp_choice:
        st.markdown("**Experiment 07:** Support Vector Classifier with TF-IDF n-grams achieving **100.0% accuracy** on maintenance complaint tickets.")
        st.info("Test this model live in the 'NLP Incident Ticket Triage' tab!")

    elif "EXP 08" in exp_choice:
        st.markdown("**Experiment 08:** Decision Tree Classifier with Gini criterion, achieving **100.0% accuracy** and extracting human-interpretable white-box rules.")
        img_p = os.path.join(plots_dir, "exp08_decision_tree_feature_importance.png")
        if os.path.exists(img_p): st.image(img_p, caption="EXP 08: Feature Importances (Bathroom Flow & Tank Level as Primary Drivers)")

    elif "EXP 09" in exp_choice:
        st.markdown("**Experiment 09:** Random Forest Ensemble (100 Trees) achieving **98.61% accuracy** for diagnosing specific fault root causes (Pipe Burst, Leakage, Night Anomaly).")

    elif "EXP 10" in exp_choice:
        st.markdown("**Experiment 10:** Hierarchical Agglomerative Document Clustering using Ward's minimum-variance linkage to discover recurring incident patterns without manual labels.")
        img_p = os.path.join(plots_dir, "exp10_hierarchical_dendrogram.png")
        if os.path.exists(img_p): st.image(img_p, caption="EXP 10: Hierarchical Document Clustering Dendrogram")

with tab_ticket_triage:
    st.subheader("💬 EXP 07: Natural Language Incident Ticket Triage (SVM Classifier)")
    st.markdown("Type any maintenance complaint or select an example to see how the Support Vector Classifier automatically categorizes tickets:")
    
    sample_tickets = [
        "Continuous water dripping from bathroom sink pipe joint under washbasin.",
        "Sudden catastrophic pipe rupture on main inlet line, pressure dropped drastically!",
        "Aerator nozzle clogged with hard limescale mineral deposits, water spraying erratically.",
        "Can we optimize garden aeration during hot sunny afternoons to save water?",
        "Water meter running at 3 AM while all household taps are shut off."
    ]
    
    selected_sample = st.selectbox("Or choose a sample incident report:", ["Custom Input..."] + sample_tickets)
    
    if selected_sample == "Custom Input...":
        user_input_ticket = st.text_area("Enter incident description:", "Water leaking under the kitchen counter sink pipe.")
    else:
        user_input_ticket = st.text_area("Enter incident description:", selected_sample)
        
    if st.button("🚀 Run SVM Classification"):
        triage_res = engine.triage_incident_ticket(user_input_ticket)
        col_r1, col_r2 = st.columns(2)
        with col_r1:
            st.success(f"**Predicted Category:** `{triage_res['category']}`")
        with col_r2:
            st.info(f"**Model Confidence:** `{triage_res['confidence']*100:.1f}%`")
            
        category_actions = {
            "LEAK": "🔧 **Action:** Dispatch plumber work order to replace worn washers or tighten pipe compression fittings.",
            "ANOMALY": "🚨 **Action:** Immediate inspection required! Trigger emergency solenoid isolation to prevent structural flooding.",
            "EQUIPMENT_FAULT": "🛠️ **Action:** Schedule technician visit for ultrasonic sensor recalibration or aerator descale cleaning.",
            "OPTIMIZATION": "💡 **Action:** Provide dynamic aeration preset recommendation to user profile."
        }
        st.markdown(category_actions.get(triage_res['category'], "Normal maintenance review."))
