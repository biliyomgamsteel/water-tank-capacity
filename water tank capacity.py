import streamlit as st
import math

# Page configuration
st.set_page_config(page_title="Arunachal Water & Fire Tank Calc", page_icon="💧", layout="wide")

# Custom CSS for a clean engineering look
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    div[data-testid="stMetricValue"] { font-size: 1.6rem; font-weight: 700; color: #1E3A8A; }
    .stAlert { border-radius: 10px; }
    .mt-tag { background-color: #e2e8f0; padding: 2px 8px; border-radius: 4px; font-weight: bold; color: #475569; }
    </style>
    """, unsafe_allow_html=True)

st.title("🚰 Water Storage & Structural Load Calculator")
st.caption("Compliant with NBC 2016 | Arunachal Pradesh Building Bye-Laws | Seismic Zone V")

# --- SIDEBAR INPUTS ---
with st.sidebar:
    st.header("🏢 Project Parameters")
    project = st.text_input("Project Name", "Capital Complex Project")
    occupancy = st.selectbox("Occupancy Type", ["Residential", "Office", "Hotel", "Educational"])
    occupants = st.number_input("Total Occupants", min_value=1, value=30)
    
    st.subheader("📐 Building Specs")
    height = st.number_input("Building Height (m)", min_value=0.0, value=14.8)
    floor_area = st.number_input("Typical Floor Area (sqm)", min_value=0.0, value=350.0)
    
    st.subheader("🌧️ RWH & Roofing")
    catchment = st.number_input("Rooftop Catchment Area (sqm)", min_value=0.0, value=200.0)
    roof_type = st.selectbox("Roof Material", ["CGI Sheet (Eff. 0.9)", "Concrete/RCC (Eff. 0.7)"])
    rainfall = st.slider("Annual Rainfall (mm)", 1500, 4000, 2500)

# --- CALCULATIONS ---

# 1. Domestic
lpcd = {"Residential": 135, "Office": 45, "Hotel": 180, "Educational": 45}[occupancy]
dom_daily = occupants * lpcd
dom_total_store = dom_daily * 2 # 48-hour reserve for reliability

# 2. Fire Fighting (NBC 2016)
def get_fire_req(h, area):
    if h <= 15:
        return (50000, 5000) if area > 250 else (0, 5000)
    elif 15 < h <= 30:
        return (75000, 10000)
    elif 30 < h <= 45:
        return (100000, 20000)
    return (200000, 20000)

ug_fire, oh_fire = get_fire_req(height, floor_area)

# 3. Rainwater
coeff = 0.9 if "CGI" in roof_type else 0.7
rwh_potential = catchment * (rainfall/1000) * coeff * 1000
rwh_storage = max((rwh_potential * 0.05), (catchment * 20))

# Final Combined Capacities
total_oh_liters = (dom_total_store * 0.33) + oh_fire
total_ug_liters = (dom_total_store * 0.67) + ug_fire + rwh_storage

# Conversion to MT (1000L = 1 MT)
total_oh_mt = total_oh_liters / 1000
total_ug_mt = total_ug_liters / 1000
fire_total_mt = (ug_fire + oh_fire) / 1000

# --- DASHBOARD DISPLAY ---

st.subheader("📝 Breakdown of Requirements")
m1, m2, m3, m4 = st.columns(4)

with m1:
    st.metric("Domestic Daily", f"{dom_daily} L")
    st.caption(f"Reserve: {dom_total_store} L")
with m2:
    # SEPARATE FIRE TAG
    st.metric("Fire Reserve", f"{ug_fire + oh_fire} L", delta="Static Storage", delta_color="inverse")
    st.markdown(f"Weight: **{fire_total_mt:.2f} MT**")
with m3:
    st.metric("RWH Storage", f"{math.ceil(rwh_storage)} L")
    st.caption("Arunachal Mandatory")
with m4:
    st.metric("Annual Harvest", f"{math.ceil(rwh_potential/1000)} m³")
    st.caption("Potential Savings")

st.divider()

col_ug, col_oh = st.columns(2)

with col_ug:
    st.error(f"### 🏗️ Underground Tank: {math.ceil(total_ug_liters)} L")
    st.markdown(f"📊 **Structural Load:** `{total_ug_mt:.2f} Metric Tonnes`")
    st.write(f"**Includes:** {math.ceil(dom_total_store*0.67)}L Dom + {ug_fire}L Fire + {math.ceil(rwh_storage)}L RWH")
    
    # Dimensions
    ug_depth = 2.5 if total_ug_liters > 50000 else 1.8
    ug_side = math.sqrt((total_ug_liters/1000)/ug_depth)
    st.info(f"📐 Size: {ug_side:.2f}m x {ug_side:.2f}m x {ug_depth}m Depth")

with col_oh:
    st.info(f"### 🏛️ Overhead Tank: {math.ceil(total_oh_liters)} L")
    st.markdown(f"📊 **Structural Load:** `{total_oh_mt:.2f} Metric Tonnes`")
    st.write(f"**Includes:** {math.ceil(dom_total_store*0.33)}L Dom + {oh_fire}L Fire")
    
    # Dimensions
    oh_side = math.sqrt((total_oh_liters/1000)/1.5)
    st.success(f"📐 Size: {oh_side:.2f}m x {oh_side:.2f}m x 1.5m Depth")

st.divider()

# --- REPORT DOWNLOAD ---
report = f"""
PROJECT REPORT: {project}
---------------------------------------------
Occupancy: {occupancy} | Total Users: {occupants}
Building Height: {height}m | Floor Area: {floor_area}sqm

CAPACITY SUMMARY:
1. Fire Fighting Reserve: {ug_fire + oh_fire} Liters ({fire_total_mt:.2f} MT)
2. Domestic Storage (Total): {dom_total_store} Liters ({dom_total_store/1000:.2f} MT)
3. RWH Minimum Requirement: {math.ceil(rwh_storage)} Liters

FINAL DESIGN TANK CAPACITIES:
- UNDERGROUND: {math.ceil(total_ug_liters)} Liters ({total_ug_mt:.2f} Metric Tonnes)
- OVERHEAD:    {math.ceil(total_oh_liters)} Liters ({total_oh_mt:.2f} Metric Tonnes)

Notes: Structural design must account for the {total_oh_mt:.2f} MT dead load on the roof slab.
"""

st.download_button("💾 Download Full Tech Report", report, file_name="Tank_Design_Report.txt")
