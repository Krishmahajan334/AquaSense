---
title: "Machine Learning Lab Mini Project (EXP 11)"
subtitle: "Smart Suggestions for Water Management and Control (AquaSense)"
author: "Krish Mahajan (24UCS056) & Pranav Chougule (24UCS021)"
geometry: "a4paper, margin=6mm"
output: pdf_document
---

<style>
@page {
  size: A4 portrait;
  margin: 6mm 8mm 6mm 8mm;
}
body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  color: #1a202c;
  line-height: 1.18;
  font-size: 9.2px;
  background-color: #ffffff;
  margin: 0;
  padding: 0;
}
.header-box {
  text-align: center;
  border-bottom: 1.5px solid #2b6cb0;
  padding-bottom: 2px;
  margin-bottom: 3px;
}
.header-box h2 {
  margin: 0;
  font-size: 12.5px;
  color: #2b6cb0;
  text-transform: uppercase;
  letter-spacing: 0.3px;
}
.header-box h4 {
  margin: 1px 0 0 0;
  font-size: 9.5px;
  font-weight: 500;
  color: #4a5568;
}
.title-badge {
  display: inline-block;
  background: #ebf8ff;
  color: #2b6cb0;
  border: 1px solid #bee3f8;
  padding: 1px 5px;
  border-radius: 3px;
  font-weight: 600;
  font-size: 8.5px;
  margin-top: 1px;
}
.meta-table {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 3px;
  background: #f7fafc;
  border: 1px solid #e2e8f0;
}
.meta-table td {
  padding: 2px 4px;
  font-size: 9px;
  border-bottom: 1px solid #edf2f7;
}
.meta-table td.label {
  font-weight: 600;
  color: #2d3748;
  width: 18%;
  background: #edf2f7;
}
h3.section-title {
  color: #2b6cb0;
  border-left: 2.5px solid #3182ce;
  padding-left: 4px;
  font-size: 10px;
  margin-top: 3px;
  margin-bottom: 2px;
  text-transform: uppercase;
  letter-spacing: 0.2px;
}
p {
  margin: 0 0 2.5px 0;
  text-align: justify;
}
ul, ol {
  margin: 0 0 2.5px 0;
  padding-left: 13px;
}
li {
  margin-bottom: 1px;
}
.table-data {
  width: 100%;
  border-collapse: collapse;
  margin: 2px 0 2px 0;
  font-size: 8.6px;
}
.table-data th {
  background-color: #2b6cb0;
  color: #ffffff;
  padding: 2px 3px;
  text-align: left;
  font-weight: 600;
}
.table-data td {
  padding: 1.5px 3px;
  border: 1px solid #cbd5e0;
}
.table-data tr:nth-child(even) {
  background-color: #f7fafc;
}
.badge-tag {
  background-color: #edf2f7;
  color: #2d3748;
  padding: 0 2px;
  border-radius: 2px;
  font-size: 8px;
  font-family: monospace;
}
.page-break {
  page-break-before: always;
  break-before: page;
}
.signature-box {
  display: flex;
  justify-content: space-between;
  margin-top: 8px;
  font-size: 9px;
}
</style>

<!-- ================= PAGE 1 ================= -->
<div class="header-box">
  <h2>Department of Computer Science & Engineering</h2>
  <h4>DKTE Society's Textile & Engineering Institute, Ichalkaranji</h4>
  <div class="title-badge">Machine Learning Lab (T.Y. B.Tech CSE) &bull; Experiment No. 11: Mini Project Report</div>
</div>

<table class="meta-table">
  <tr>
    <td class="label">1. Project Topic:</td>
    <td><strong>Smart Suggestions for Water Management and Control (AquaSense ML Engine)</strong></td>
  </tr>
  <tr>
    <td class="label">2. PRN & Names:</td>
    <td>
      <strong>Krish Mahajan</strong> (PRN: 24UCS056) &nbsp;|&nbsp; 
      <strong>Pranav Chougule</strong> (PRN: 24UCS021)
    </td>
  </tr>
  <tr>
    <td class="label">Academic Details:</td>
    <td>Third Year B.Tech (CSE) &mdash; Semester V &nbsp;|&nbsp; Course Code: CS309</td>
  </tr>
</table>

<h3 class="section-title">3. Project Description</h3>
<p>
Conventional water distribution networks in residential complexes, universities, and commercial buildings are strictly <em>reactive</em>. Total consumption is recorded only periodically via manual utility meters, leaving concealed pipe seepages, dripping fixtures, and catastrophic main ruptures undetected until noticeable infrastructure damage or severe shortages occur.
</p>
<p>
The <strong>AquaSense ML Engine</strong> addresses this by establishing an adaptive, closed-loop cyber-physical digital twin. It processes real-time telemetry from multiple distribution zones (Kitchen, Bathroom, Garden), overhead tank levels, supply replenishment lines, and ambient weather parameters (temperature, rainfall). The core objectives of the system are:
</p>
<ol>
  <li><strong>Intelligent Multi-Zone Demand Forecasting:</strong> Predicts short-term hourly water demand to schedule pump replenishment efficiently and prevent tank dry-outs.</li>
  <li><strong>Proactive Anomaly & Leak Detection:</strong> Differentiates normal human usage peaks from hazardous pipe ruptures or creeping nighttime leaks, enabling automated shutoff commands.</li>
  <li><strong>Dynamic Aeration & Conservation Tiers:</strong> Recommends dynamic aeration percentages (0% to 100%) and categorizes system state into 4 governance tiers (Optimal, Moderate, Aggressive, Emergency) to enforce water conservation while preserving utility pressure.</li>
  <li><strong>Automated Natural Language Ticket Triage:</strong> Employs natural language processing to classify maintenance complaint logs and automatically dispatch urgent plumber work orders.</li>
</ol>

<h3 class="section-title">4. Dataset Information</h3>
<p>
The model is trained and validated on two domain datasets modeled on residential plumbing flow standards (6–12 L/min per fixture) and academic lab curriculum standards:
</p>
<ul>
  <li><strong>Telemetry Dataset (<code>aquasense_telemetry_60d.csv</code>):</strong> <strong>1,440 continuous hourly records</strong> (60 days) tracking multi-zone flow rates, diurnal patterns, and induced burst anomalies.</li>
  <li><strong>Incident Logs Dataset (<code>aquasense_incident_tickets.csv</code>):</strong> <strong>135 maintenance complaint logs</strong> with natural language incident descriptions.</li>
</ul>

<table class="table-data">
  <thead>
    <tr>
      <th style="width: 25%;">Feature Name</th>
      <th style="width: 14%;">Data Type</th>
      <th>Engineering Significance & Domain Context</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>Hour</code>, <code>IsWeekend</code></td>
      <td>Integer / Binary</td>
      <td>Captures diurnal cycles: morning rush (7–10 AM), evening cooking (6–9 PM), and weekend surges.</td>
    </tr>
    <tr>
      <td><code>Temperature_C</code>, <code>Rainfall_mm</code></td>
      <td>Float</td>
      <td>Weather variables dictating automated lawn irrigation needs and evaporation factors.</td>
    </tr>
    <tr>
      <td><code>KitchenFlow_Lmin</code>, <code>BathroomFlow_Lmin</code>, <code>GardenFlow_Lmin</code></td>
      <td>Float (L/min)</td>
      <td>Granular sub-meter flow telemetry across designated residential and utility zones.</td>
    </tr>
    <tr>
      <td><code>TotalOutputFlow_Lmin</code></td>
      <td>Float (L/min)</td>
      <td>Aggregated instantaneous discharge demand of the entire plumbing distribution manifold.</td>
    </tr>
    <tr>
      <td><code>TankLevel_Pct</code></td>
      <td>Float (%)</td>
      <td>Continuous volume level of the central storage tank (ranging from 0% to 100%).</td>
    </tr>
    <tr>
      <td><code>WaterSaved_L</code></td>
      <td>Float (Liters)</td>
      <td>Conserved water volume achieved via dynamic aeration restriction and pressure governance.</td>
    </tr>
    <tr>
      <td><code>IsAnomaly</code>, <code>AnomalyType</code></td>
      <td>Binary / Text</td>
      <td>Ground-truth fault flags: <span class="badge-tag">NORMAL</span>, <span class="badge-tag">PIPE_BURST</span>, <span class="badge-tag">LEAKAGE</span>, <span class="badge-tag">NIGHT_ANOMALY</span>.</td>
    </tr>
    <tr>
      <td><code>ConservationTier</code></td>
      <td>Integer (0–3)</td>
      <td>Target governance class: 0 (Optimal), 1 (Moderate), 2 (Aggressive), 3 (Emergency Shutdown).</td>
    </tr>
  </tbody>
</table>

<!-- ================= PAGE 2 ================= -->
<div class="page-break"></div>

<h3 class="section-title">5. Techniques Used (Curriculum Mapping: EXP 01 &ndash; EXP 10)</h3>
<p>
The AquaSense ML suite directly implements the machine learning techniques covered throughout the lab experiments into a unified inference engine:
</p>

<table class="table-data">
  <thead>
    <tr>
      <th style="width: 10%;">Exp #</th>
      <th style="width: 24%;">Algorithm & Technique</th>
      <th style="width: 44%;">Target Problem in AquaSense</th>
      <th style="width: 22%;">Empirical Result</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>EXP 01</strong></td>
      <td>NumPy & Pandas Pipeline</td>
      <td>Telemetry ingestion, data wrangling, missing-value handling, and exploratory analysis.</td>
      <td>1,440 cleaned records, 0 nulls, automated time-series profiling.</td>
    </tr>
    <tr>
      <td><strong>EXP 02</strong></td>
      <td>Simple Linear Regression</td>
      <td>Mathematical modeling of total outflow rate versus volume of water saved ($L$) via aeration.</td>
      <td>$y = 9.96x - 2.46$<br><strong>$R^2 = 0.8537$</strong></td>
    </tr>
    <tr>
      <td><strong>EXP 03</strong></td>
      <td>Multiple Linear Regression</td>
      <td>Multi-factor household demand forecasting using zone flows, time, weekend flag, and weather.</td>
      <td><strong>$R^2 = 1.0000$</strong><br>$MSE \approx 0.0000$</td>
    </tr>
    <tr>
      <td><strong>EXP 04</strong></td>
      <td>Logistic Regression (Binary)</td>
      <td>Rapid classification of creeping pipe seepage and abnormal night-time consumption spikes.</td>
      <td><strong>Accuracy: 88.06%</strong><br>(Balanced class weights)</td>
    </tr>
    <tr>
      <td><strong>EXP 05</strong></td>
      <td>Multiclass Logistic Regression</td>
      <td>Deciding the appropriate conservation policy tier (Optimal, Moderate, Aggressive, Emergency).</td>
      <td><strong>Accuracy: 99.72%</strong><br>(Multinomial softmax)</td>
    </tr>
    <tr>
      <td><strong>EXP 06</strong></td>
      <td>Artificial Neural Network (MLP)</td>
      <td>Non-linear continuous dynamic aeration regulation (4 inputs $\rightarrow$ 32 $\rightarrow$ 16 $\rightarrow$ continuous aeration %).</td>
      <td><strong>$R^2 = 0.9670$</strong><br>(ReLU activations, Adam)</td>
    </tr>
    <tr>
      <td><strong>EXP 07</strong></td>
      <td>Support Vector Classifier (SVC)</td>
      <td>Natural Language Processing (NLP) text triage of user incident logs into 4 diagnostic classes.</td>
      <td><strong>Accuracy: 100.0%</strong><br>(TF-IDF + Linear Kernel)</td>
    </tr>
    <tr>
      <td><strong>EXP 08</strong></td>
      <td>Decision Tree Classifier</td>
      <td>Extracting explainable, human-readable threshold rules and evaluating feature importances.</td>
      <td><strong>Accuracy: 100.0%</strong><br>Top Driver: Bathroom Flow</td>
    </tr>
    <tr>
      <td><strong>EXP 09</strong></td>
      <td>Random Forest Classifier</td>
      <td>Ensemble bagging classifier (100 estimators) diagnosing specific pipe anomaly root causes.</td>
      <td><strong>Accuracy: 98.61%</strong><br>(High sensor noise immunity)</td>
    </tr>
    <tr>
      <td><strong>EXP 10</strong></td>
      <td>Hierarchical Clustering</td>
      <td>Unsupervised grouping of unstructured incident tickets using Ward's minimum-variance linkage.</td>
      <td>Dendrogram visualization across Euclidean distance.</td>
    </tr>
  </tbody>
</table>

<h3 class="section-title">6. Practical Engineering Applications</h3>
<ul>
  <li><strong>Smart Residential Societies & High-Rises:</strong> Enables granular zone-wise billing, proactive leak warnings, and automated aeration actuation during low-tank periods, cutting domestic water wastage by up to 35%.</li>
  <li><strong>University Campuses, Hostels & Hospitals:</strong> Ensures uninterrupted reserve maintenance during peak morning hours while mitigating overnight pipeline leaks autonomously.</li>
  <li><strong>Municipal Water Distribution Networks:</strong> Provides early burst localization to avert catastrophic street flooding and save millions of liters of treated drinking water.</li>
  <li><strong>Preventive IoT Maintenance Automation:</strong> Bridges telemetry directly with automated alerting systems (e.g., Telegram Bot API) to dispatch plumbers with pre-diagnosed incident categories.</li>
</ul>

<hr style="border: 0; border-top: 1px solid #cbd5e0; margin-top: 14px;">
<div class="signature-box">
  <div>
    <strong>Student Signatures:</strong><br><br>
    1. ____________________ (Krish Mahajan - 24UCS056)<br><br>
    2. ____________________ (Pranav Chougule - 24UCS021)
  </div>
  <div style="text-align: right;">
    <strong>Marks / Grade:</strong> _______________<br><br><br>
    <strong>Staff In-charge Signature:</strong> ____________________
  </div>
</div>
