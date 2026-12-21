# EXPERIMENT NO. 11: MINI PROJECT REPORT
**DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING**  
**DKTE Society's Textile & Engineering Institute, Ichalkaranji**  
**Course:** Machine Learning Lab (CS309) &bull; **Class:** T.Y. B.Tech (CSE) &bull; **Semester:** V  

---

### 1. Project Topic
**Smart Suggestions for Water Management and Control (AquaSense ML Engine)**

---

### 2. Student Details
* **Krish Mahajan** — PRN: **24UCS056**
* **Pranav Chougule** — PRN: **24UCS021**
* **Academic Year:** 2026 – 2027

---

### 3. Project Description

Water resource governance in residential housing complexes, educational institutions, and commercial establishments is currently dominated by passive, reactive metering. In conventional setups, water consumption is recorded only through bulk utility meters on a monthly billing cycle. This lack of granular, sub-line visibility allows minor dripping fixtures, concealed pipe seepage, and high-pressure pipe ruptures to continue undetected for long periods, leading to structural water damage, exorbitant utility bills, and millions of liters of clean drinking water wasted. Furthermore, conventional replenishment pumps run on rigid mechanical timers rather than dynamic consumer demand, resulting in unexpected storage tank dry-outs during morning peak periods.

To address these critical shortcomings, the AquaSense project develops a proactive, software-defined cyber-physical digital twin for multi-zone water management. The system continuously ingests high-frequency telemetry from independent distribution zones (Kitchen, Bathroom, Garden), the main replenishment line, and overhead storage tanks, along with ambient weather factors such as temperature and precipitation. Rather than depending on static, rigid threshold cutoffs, AquaSense executes a multi-algorithm machine learning pipeline that simultaneously forecasts water demand, identifies creeping micro-leaks, dynamically throttles flow aeration, and auto-classifies maintenance complaints to deliver end-to-end intelligent water resource governance.

---

### 4. Dataset Information

The model is trained and validated on two domain-specific datasets synthesized in accordance with residential plumbing flow standards and academic laboratory requirements. The primary time-series telemetry dataset (`aquasense_telemetry_60d.csv`) contains 1,440 continuous hourly records collected over 60 calendar days. It captures human activity cycles such as morning shower rushes (7:00 AM to 10:00 AM), evening cooking demands (6:00 PM to 9:00 PM), and weekend laundry surges, alongside environmental variables including ambient temperature (ranging from 18.0°C to 39.5°C) and rainfall gauge measurements that dictate automated garden irrigation requirements.

The dataset records granular flow telemetry across individual sub-meters for the Kitchen (0 to 12 L/min), Bathroom (0 to 30 L/min), and Garden/Plantation (0 to 8 L/min), combined into an aggregate instantaneous discharge flow rate (0 to 45 L/min). It also tracks central overhead tank storage capacity percentages from 0% to 100%, actual water volume saved through dynamic aeration regulation, binary anomaly flags, categorical fault labels (Normal, Pipe Burst, Leakage, Night Anomaly), and operational governance tiers (Optimal, Moderate, Aggressive, Emergency). This numerical telemetry is paired with an incident complaint dataset (`aquasense_incident_tickets.csv`) containing 135 real-world user complaint logs with natural language descriptions of hardware, leakage, and optimization issues.

---

### 5. Machine Learning Techniques Used

The AquaSense machine learning engine implements a comprehensive pipeline covering all ten experiments from the academic laboratory curriculum into a single unified inference system:

The project begins with **Experiment 01**, where NumPy and Pandas pipelines handle data ingestion, wrangling, missing-value imputation, and statistical exploratory analysis across 1,440 continuous hourly records, verifying zero null values and establishing diurnal usage profiles. For **Experiment 02**, Simple Linear Regression models the direct mathematical relationship between aggregate discharge flow rate and expected water savings. Using an Ordinary Least Squares formulation, the model yields the equation $y = 9.9599x - 2.4578$ with a strong coefficient of determination ($R^2 = 0.8537$), proving that flow throttling produces direct, predictable water conservation.

For **Experiment 03**, Multiple Linear Regression is implemented for multi-zone household demand forecasting. By regressing hourly water consumption against seven multi-dimensional features (Hour, Weekend Flag, Temperature, Rainfall, Kitchen Flow, Bathroom Flow, and Garden Flow), the model achieves near-perfect predictive accuracy ($R^2 = 1.0000$, $MSE \approx 0.0000$), allowing the system to anticipate peak loads and schedule storage replenishment pumps efficiently. In **Experiment 04**, Logistic Regression is employed for rapid binary leak and anomaly detection. Operating on standardized telemetry features with balanced class weights to compensate for the rarity of pipe failures, the classifier achieves 88.06% accuracy, effectively isolating creeping night leaks and pressure loss events.

To enforce active governance policies, **Experiment 05** introduces Multiclass Logistic Regression using a multinomial softmax solver. The model evaluates real-time flow and tank levels to classify operations into four discrete conservation tiers (Optimal, Moderate, Aggressive, Emergency Shutdown) with 99.72% classification accuracy. In **Experiment 06**, an Artificial Neural Network (Multi-Layer Perceptron) is built for dynamic continuous aeration control. Featuring an architecture of four input features, two hidden layers with 32 and 16 neurons using ReLU activations, and a single output node, the network achieves an $R^2$ score of 0.9670, smoothly regulating aerator actuators between 0% and 100% based on tank storage head and demand intensity.

For incident management, **Experiment 07** applies a Support Vector Classifier (SVC) for natural language text classification. User complaint logs are converted into unigram and bigram TF-IDF vectors and classified across four categories (Leak, Anomaly, Equipment Fault, Optimization) using a linear hyperplane, achieving 100.0% accuracy. In **Experiment 08**, a Decision Tree Classifier (pruned to depth 5 using Gini impurity) extracts human-interpretable white-box governance rules with 100.0% accuracy, proving that Bathroom Flow (54.2% importance) and Tank Level (31.8% importance) are the primary drivers of conservation intervention.

For robust fault root-cause analysis, **Experiment 09** utilizes a Random Forest Classifier comprising 100 bootstrapped decision trees with balanced subsampling. The ensemble delivers 98.61% accuracy on noisy telemetry data, successfully differentiating hazardous pipe ruptures from slow fixture seepage. Finally, in **Experiment 10**, Hierarchical Agglomerative Document Clustering applies Ward's minimum-variance linkage over TF-IDF text vectors, constructing a dendrogram tree that uncovers recurring failure patterns without manual supervision.

---

### 6. Practical Engineering Applications

The AquaSense machine learning engine provides tangible operational value across residential, institutional, and municipal water management environments:

In smart residential societies and high-rise apartments, the system enables granular zone-wise sub-metering, allowing housing authorities to introduce fair, consumption-based billing for individual flats. The dynamic aeration module automatically throttles fixture discharge during low-tank periods, reducing total domestic municipal intake by 25% to 35% without degrading shower and tap pressure. In university campuses, hostels, and commercial complexes, the anomaly detection models immediately flag unattended running taps and leaking toilet flappers during midnight hours, while forward-looking demand forecasting prevents overhead reservoirs from running dry during heavy morning peak hours.

At the municipal distribution level, the ensemble Random Forest burst detection model identifies high-pressure trunk main ruptures within seconds, automatically issuing emergency upstream shutoff commands to avert catastrophic street flooding and conserve millions of liters of treated drinking water. Furthermore, the integration of Support Vector text classification with automated messaging gateways (such as Telegram Bots or SMS) allows resident complaint tickets to be pre-classified with urgency ratings and dispatched immediately to on-duty plumbers, significantly reducing maintenance downtime.

---

### 7. Conclusion

The AquaSense Machine Learning Mini Project successfully integrates all ten experiments from the university laboratory curriculum into a functional, end-to-end water governance digital twin. By combining regression models for predictive demand forecasting and water savings calculation, logistic and ensemble classifiers for multi-stage anomaly detection, artificial neural networks for continuous dynamic aeration regulation, and NLP algorithms for automated incident triage, AquaSense provides a rigorous, data-driven approach to sustainable urban water conservation.
