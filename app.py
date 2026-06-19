import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime

st.set_page_config(page_title="Industrial Gas Safety & Leak Detection", layout="wide")

st.title("🏭 Industrial Gas Management & Leak Detection System")

st.markdown("""
This system monitors:
- Gas inventory & reorder risk
- Leak detection via mass balance
- Atmospheric safety thresholds (O₂, LEL, toxic gases)
- Cylinder compliance tracking
""")

# -----------------------------
# STEP 1: INVENTORY MODULE
# -----------------------------
st.header("📦 Gas Inventory Registry")

inventory_data = st.data_editor(
    pd.DataFrame({
        "Gas ID": ["G-101", "G-102"],
        "Name": ["Oxygen", "Nitrogen"],
        "CAS#": ["7782-44-7", "7727-37-9"],
        "Hazard Class": ["Oxidizer", "Inert"],
        "Storage Type": ["Cylinder", "Tank"],
        "Quantity (kg)": [500, 1200],
        "Max Stock (kg)": [1000, 2000],
        "Daily Consumption (kg/day)": [50, 80],
        "Lead Time (days)": [5, 7]
    }),
    num_rows="dynamic"
)

def compute_doc(row):
    if row["Daily Consumption (kg/day)"] == 0:
        return np.inf
    return row["Quantity (kg)"] / row["Daily Consumption (kg/day)"]

st.subheader("📊 Days of Cover & Reorder Status")

alerts = []

for _, row in inventory_data.iterrows():
    doc = compute_doc(row)
    lead_time = row["Lead Time (days)"]

    if doc <= lead_time + 3:
        status = "🛑 REORDER NOW"
    elif doc <= lead_time + 7:
        status = "⚠️ ORDER SOON"
    elif doc > lead_time + 14:
        status = "📦 EXCESS STOCK"
    else:
        status = "OK"

    alerts.append({
        "Gas": row["Name"],
        "Days of Cover": round(doc, 2),
        "Status": status
    })

st.dataframe(pd.DataFrame(alerts), use_container_width=True)

# -----------------------------
# STEP 2: LEAK DETECTION
# -----------------------------
st.header("🔍 Leak Detection (Mass Balance)")

col1, col2, col3 = st.columns(3)

with col1:
    received = st.number_input("Gas Received (kg)", value=1000.0)

with col2:
    consumed = st.number_input("Gas Consumed (kg)", value=950.0)

with col3:
    remaining = st.number_input("Gas Remaining (kg)", value=30.0)

balance = received - consumed - remaining

st.subheader("📉 Mass Balance Result")

st.metric("Unaccounted Gas (kg)", f"{balance:.2f}")

if received > 0:
    loss_pct = (balance / received) * 100
else:
    loss_pct = 0

st.metric("Loss %", f"{loss_pct:.2f}%")

if loss_pct > 10:
    st.error("CRITICAL: Stop non-essential processes & initiate full inspection")
elif loss_pct > 5:
    st.warning("HIGH ALERT: Investigate leaks immediately")
elif loss_pct > 3:
    st.warning("INVESTIGATE: Possible leak or reporting error")
else:
    st.success("System within acceptable balance range")

# -----------------------------
# STEP 3: ATMOSPHERIC MONITORING
# -----------------------------
st.header("🌬️ Atmospheric Monitoring")

o2 = st.slider("Oxygen Level (%)", 15.0, 25.0, 20.9)
lel = st.slider("Combustible Gas (% LEL)", 0, 100, 5)
toxic = st.slider("Toxic Gas (% IDLH)", 0, 100, 5)

st.subheader("Oxygen Status")
if o2 < 18:
    st.error("EVACUATE IMMEDIATELY — Oxygen deficiency")
elif o2 < 19.5:
    st.warning("WARNING — Oxygen deficiency risk")
elif o2 > 23.5:
    st.warning("OXYGEN ENRICHMENT — Fire hazard")
else:
    st.success("Normal O₂ level")

st.subheader("Combustible Gas Status")
if lel > 25:
    st.error("EVACUATE — High combustible gas")
elif lel >= 10:
    st.warning("ALERT — Investigate leak source")
else:
    st.success("Normal combustible gas level")

st.subheader("Toxic Gas Status")
if toxic > 50:
    st.error("HIGH ALARM — Evacuate immediately")
elif toxic > 10:
    st.warning("WARNING — Investigate exposure source")
else:
    st.success("Safe toxic gas level")

# -----------------------------
# STEP 4: CYLINDER COMPLIANCE
# -----------------------------
st.header("🧯 Cylinder Compliance Tracker")

cylinders = st.data_editor(
    pd.DataFrame({
        "Cylinder ID": ["C-001", "C-002"],
        "Gas": ["Oxygen", "Nitrogen"],
        "Next Retest (days)": [20, 90],
        "Location": ["Plant A", "Plant B"]
    }),
    num_rows="dynamic"
)

def classify(row):
    if row["Next Retest (days)"] < 0:
        return "🚫 OVERDUE (DO NOT USE)"
    elif row["Next Retest (days)"] < 30:
        return "⚠️ DUE SOON"
    else:
        return "✅ COMPLIANT"

cylinders["Status"] = cylinders.apply(classify, axis=1)

st.dataframe(cylinders, use_container_width=True)

# -----------------------------
# FOOTER
# -----------------------------
st.markdown("---")
st.markdown("⚠️ Safety systems must always prioritize evacuation over production continuity.")