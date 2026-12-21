"""
AquaSense Synthetic Dataset Generator
Simulates realistic multi-zone residential telemetry spanning 60 days of hourly water usage,
incorporating:
- Diurnal consumption cycles (morning shower rush, evening kitchen dinner rush, afternoon garden schedule)
- Tank level dynamics & supply replenishment
- Weather influence (ambient temperature, rainfall)
- Induced anomalies (pipe bursts, gradual leaks, sensor freeze)
- Conservation feedback & dynamic aeration response
- User incident tickets for NLP classification
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import os

def generate_aquasense_dataset(num_days=60, seed=42):
    np.random.seed(seed)
    
    start_time = datetime(2026, 8, 1, 0, 0, 0)
    total_hours = num_days * 24
    
    timestamps = [start_time + timedelta(hours=i) for i in range(total_hours)]
    
    data = []
    
    # Tank state tracking (0 to 100%)
    current_tank_level = 85.0
    
    # Pre-generate some incident tickets text pool
    # Rich and diverse incident tickets text pool representing realistic consumer complaints
    ticket_categories = {
        'LEAK': [
            "Continuous slight flow observed under bathroom sink pipe connector.",
            "Water dripping steadily from kitchen tap even when shut.",
            "Moisture on bathroom wall near concealed pipeline, suspicious seepage.",
            "Garden drip irrigation line ruptured, water pooling rapidly on lawn.",
            "Slow continuous meter ticking during night hours when all taps are off.",
            "Puddle forming around main water inlet valve, suspect joint leak.",
            "Water leaking from ceiling below the overhead storage water tank.",
            "Small continuous dribble from toilet flush cistern valve.",
            "Wet patches on lawn near buried underground feeder water pipe.",
            "Pipe joint is leaking drops continuously under the washbasin."
        ],
        'ANOMALY': [
            "Sudden massive pressure drop accompanied by maximum flow rate spike.",
            "Water meter jumped unexpectedly high within 15 minutes in kitchen zone.",
            "Unusually high flow rate detected at 3 AM with no occupants awake.",
            "Severe pipe burst warning triggered on main supply manifold.",
            "Tank level dropped by 40% in under one hour without pump running.",
            "Rapid pulsing flow detected in bathroom mainline.",
            "Catastrophic line pressure rupture, water gushing onto the driveway.",
            "Water flow spiked dramatically without any valves opened inside.",
            "Pressure fluctuating wildly with loud vibrating water hammer bangs."
        ],
        'EQUIPMENT_FAULT': [
            "Aerator nozzle appears clogged with mineral limescale deposits.",
            "Solenoid valve stuck in open position, not responding to electrical shutoff.",
            "Flow sensor reading 0.0 L/min despite visual observation of water running.",
            "Ultrasonic tank level sensor oscillating wildly between 10% and 90%.",
            "Servo motor on aeration regulator buzzing and overheating.",
            "Pressure regulator gauge diaphragm torn, valve unable to throttle.",
            "Water is slow and sometimes stops and then makes buzzing humming sound and rattling noise.",
            "Tap flow is very slow, cuts off intermittently, and makes loud vibrating grinding sound.",
            "Water flow stopped abruptly then resumes with spitting air bubbles and vibrating pipes.",
            "Valve makes loud squealing whistling noise when opening and water flow trickles slowly.",
            "Motor running continuously but water output is zero and valve is jammed."
        ],
        'WATER_QUALITY': [
            "Dirty and slow smelling foul muddy water coming from taps.",
            "Water appears yellow brown and smells like sewage and rotten rust.",
            "Foul odor and turbid brown sediment coming out of kitchen faucet.",
            "Water is cloudy, has strong chemical chlorine stench and metallic taste.",
            "Muddy tap water with unpleasant stagnant smell and dirty particles.",
            "Brown discolored dirty water coming through bathroom shower with foul sulfur odor."
        ],
        'OPTIMIZATION': [
            "Request to optimize aeration schedule for garden during hot afternoons.",
            "How can we reduce bathroom shower consumption without sacrificing pressure?",
            "Auto aeration engaged smoothly and saved 35% water today.",
            "Recommendation needed for adjusting kitchen flow during dinner preparation.",
            "System successfully lowered municipal consumption below monthly target.",
            "Inquiry on best aeration percentage for vegetable plantation beds.",
            "Can we configure higher aeration throttle during college lunch break hours?",
            "Request advice on greywater recycling balance with municipal line supply."
        ]
    }
    
    incident_rows = []
    
    for idx, dt in enumerate(timestamps):
        hour = dt.hour
        day_of_week = dt.weekday()
        is_weekend = 1 if day_of_week in [5, 6] else 0
        
        # Weather simulation
        # Seasonal ambient temp (°C) varying between 20°C and 38°C
        temp = 25.0 + 8.0 * np.sin((hour - 9) * np.pi / 12) + np.random.normal(0, 1.5)
        # Occasional rain event
        rainfall = 0.0
        if np.random.rand() < 0.08:
            rainfall = round(np.random.uniform(2.0, 35.0), 1)
        
        # Base demand curves (in Litres per minute when active)
        # Morning peak: 7am - 10am; Evening peak: 6pm - 9pm
        morning_factor = np.exp(-((hour - 8)**2) / 4.0)
        evening_factor = np.exp(-((hour - 20)**2) / 4.0)
        afternoon_factor = np.exp(-((hour - 14)**2) / 6.0)
        night_factor = 0.05 if (hour >= 23 or hour <= 5) else 0.4
        
        activity_multiplier = (1.2 if is_weekend else 1.0) * (morning_factor * 2.2 + evening_factor * 1.8 + afternoon_factor * 0.8 + night_factor)
        
        # Kitchen Flow (L/min)
        kitchen_base = np.maximum(0.0, (1.8 * activity_multiplier + np.random.normal(0, 0.4)))
        
        # Bathroom Flow (L/min) - strongly driven by morning rush
        bath_rush = 4.5 * morning_factor * (1.3 if is_weekend else 1.0) + 2.0 * evening_factor
        bathroom_base = np.maximum(0.0, bath_rush + np.random.normal(0, 0.5))
        
        # Garden Flow (L/min) - suppressed if raining, active in early morning or evening
        if rainfall > 5.0:
            garden_base = 0.0
        else:
            garden_rush = 3.5 * np.exp(-((hour - 7)**2) / 2.0) + 2.5 * np.exp(-((hour - 18)**2) / 2.0)
            garden_base = np.maximum(0.0, garden_rush + np.random.normal(0, 0.3))
        
        # Baseline total output flow before anomalies
        out_flow = kitchen_base + bathroom_base + garden_base
        
        # Anomaly / Leak injection (~4% of time)
        anomaly_flag = 0
        anomaly_type = "NORMAL"
        
        rand_event = np.random.rand()
        if rand_event < 0.015:  # High flow burst / pipe fracture
            burst_add = np.random.uniform(15.0, 30.0)
            bathroom_base += burst_add
            out_flow += burst_add
            anomaly_flag = 1
            anomaly_type = "PIPE_BURST"
        elif rand_event < 0.035: # Continuous creeping leak (e.g. toilet flush flapper or garden rupture)
            leak_add = np.random.uniform(2.5, 6.0)
            kitchen_base += leak_add
            out_flow += leak_add
            anomaly_flag = 1
            anomaly_type = "LEAKAGE"
        elif rand_event < 0.045 and hour in [1, 2, 3, 4]: # Night flow anomaly
            night_leak = np.random.uniform(1.8, 4.0)
            bathroom_base += night_leak
            out_flow += night_leak
            anomaly_flag = 1
            anomaly_type = "NIGHT_ANOMALY"
            
        # Supply / Main Input Flow (Replenishment schedule: usually runs when tank < 40% or scheduled at 6am/5pm)
        main_input_flow = 0.0
        if current_tank_level < 40.0 or hour in [6, 17]:
            main_input_flow = np.random.uniform(18.0, 24.0)
            
        # Update Tank Level
        # Net change in liters per hour = (input - output) * 60 minutes
        # Assume 1000L tank (1% = 10L)
        net_liters = (main_input_flow - out_flow) * 6.0 # scaled hourly factor
        current_tank_level = np.clip(current_tank_level + (net_liters / 10.0), 5.0, 100.0)
        
        # Total daily cumulative consumption estimate (Litres)
        daily_consumption = out_flow * 60.0
        
        # Aeration logic and water saved calculation
        # Progressive aeration rule from AquaSense:
        # tank < 10%: 90%, tank < 25%: 70%, tank < 50%: 40%, tank < 75%: 15%, else 0%
        target_aeration = 0
        if current_tank_level < 10:
            target_aeration = 90
        elif current_tank_level < 25:
            target_aeration = 70
        elif current_tank_level < 50:
            target_aeration = 40
        elif current_tank_level < 75:
            target_aeration = 15
        else:
            target_aeration = 0
            
        # Water saved calculation = theoretical flow without aerator - actual flow
        # Savings roughly equal to (aeration / 100) * 0.45 * out_flow * 60
        water_saved = round((target_aeration / 100.0) * 0.45 * out_flow * 60.0, 2)
        
        # Multiclass Conservation Recommendation Tier:
        # 0: "OPTIMAL" (no intervention)
        # 1: "MODERATE_SAVING" (mild aeration 15-40%)
        # 2: "AGGRESSIVE_SAVING" (high aeration 70%+, restrict garden)
        # 3: "EMERGENCY_SHUTDOWN" (tank critical < 10% or pipe burst)
        if anomaly_type == "PIPE_BURST" or current_tank_level < 10.0:
            conservation_tier = 3 # EMERGENCY
            action_label = "EMERGENCY_SHUTDOWN"
        elif current_tank_level < 35.0 or out_flow > 18.0:
            conservation_tier = 2 # AGGRESSIVE
            action_label = "AGGRESSIVE_CONSERVATION"
        elif current_tank_level < 70.0 or out_flow > 10.0:
            conservation_tier = 1 # MODERATE
            action_label = "MODERATE_AERATION"
        else:
            conservation_tier = 0 # OPTIMAL
            action_label = "NORMAL_OPERATION"
            
        data.append({
            'Timestamp': dt.strftime('%Y-%m-%d %H:%M:%S'),
            'Hour': hour,
            'DayOfWeek': day_of_week,
            'IsWeekend': is_weekend,
            'Temperature_C': round(temp, 1),
            'Rainfall_mm': rainfall,
            'MainInputFlow_Lmin': round(main_input_flow, 2),
            'TotalOutputFlow_Lmin': round(out_flow, 2),
            'KitchenFlow_Lmin': round(kitchen_base, 2),
            'BathroomFlow_Lmin': round(bathroom_base, 2),
            'GardenFlow_Lmin': round(garden_base, 2),
            'TankLevel_Pct': round(current_tank_level, 2),
            'DailyConsumption_L': round(daily_consumption, 2),
            'AerationLevel_Pct': target_aeration,
            'WaterSaved_L': water_saved,
            'IsAnomaly': anomaly_flag,
            'AnomalyType': anomaly_type,
            'ConservationTier': conservation_tier,
            'ActionLabel': action_label
        })
        
        # Occasionally generate maintenance/support ticket based on state
        if anomaly_flag == 1:
            cat = 'ANOMALY' if anomaly_type == 'PIPE_BURST' else 'LEAK'
            txt = np.random.choice(ticket_categories[cat])
            incident_rows.append({
                'TicketID': f"TICK-{len(incident_rows)+1:04d}",
                'Timestamp': dt.strftime('%Y-%m-%d %H:%M:%S'),
                'Category': cat,
                'Description': f"{txt} [Observed at {dt.strftime('%H:%M')} in {anomaly_type}]",
                'Urgency': 'HIGH' if anomaly_type == 'PIPE_BURST' else 'MEDIUM'
            })
        elif np.random.rand() < 0.08:
            cat = np.random.choice(['EQUIPMENT_FAULT', 'WATER_QUALITY', 'OPTIMIZATION', 'LEAK'])
            txt = np.random.choice(ticket_categories[cat])
            incident_rows.append({
                'TicketID': f"TICK-{len(incident_rows)+1:04d}",
                'Timestamp': dt.strftime('%Y-%m-%d %H:%M:%S'),
                'Category': cat,
                'Description': txt,
                'Urgency': 'HIGH' if cat in ['WATER_QUALITY', 'ANOMALY'] else ('LOW' if cat == 'OPTIMIZATION' else 'MEDIUM')
            })
            
    df_telemetry = pd.DataFrame(data)
    df_tickets = pd.DataFrame(incident_rows)
    
    return df_telemetry, df_tickets

if __name__ == '__main__':
    out_dir = os.path.dirname(os.path.abspath(__file__))
    df_telemetry, df_tickets = generate_aquasense_dataset(num_days=60)
    
    telemetry_path = os.path.join(out_dir, 'aquasense_telemetry_60d.csv')
    tickets_path = os.path.join(out_dir, 'aquasense_incident_tickets.csv')
    
    df_telemetry.to_csv(telemetry_path, index=False)
    df_tickets.to_csv(tickets_path, index=False)
    
    print(f"✅ Generated Telemetry Dataset: {telemetry_path} ({len(df_telemetry)} records)")
    print(f"✅ Generated Support Tickets Dataset: {tickets_path} ({len(df_tickets)} records)")
