import streamlit as st
import math

# Page configuration
st.set_page_config(page_title="Arunachal Tank Design Pro", page_icon="🏗️", layout="wide")

# Custom CSS for a professional engineering look
st.markdown("""
    <style>
    .main { background-color: #f8fafc; }
    div[data-testid="stMetricValue"] { font-size: 1.7rem; font-weight: 800; color: #1e3a8a; }
    .stNumberInput { margin-bottom: 10px; }
    .roof-warning { color: #b91c1c; font-weight: bold; background-color: #fee2e2; padding: 10px; border-radius: 8px; border: 1px solid #f87171; }
    </style>
    """, unsafe_allow_html=True)

st.title("🏙️ Professional 4-Tank Distribution System")
st.caption("Manual Capacity Control | NBC 2016 & Arunachal Building Bye-Laws")

# --- SIDEBAR: BUILDING & RWH ---
with st.sidebar:
    st.header("🏢 1. Building Specs")
    b_type = st.selectbox("Building Type", 
                          ["Residential (Apartments)", "Office/Commercial", "Hotel", "Educational"])
    occupants = st.number_input("Total Design Population", min_value=1, value=60)
    height = st.number_input("Building Height (m)", min_value=0.0, value=16.0)
    floor_area = st.number_input("Typical Floor Area (sqm)", min_value=0.0, value=400.0)
    
    st.header("🌧️ 2. Rainwater Harvesting")
    catchment = st.number_input("Rooftop Catchment Area (sqm)", min_value=0.0, value=250.0)
    rainfall = st.slider("Annual Rainfall (mm)", 1000, 4000, 2500)

# --- ENGINE: BASE CALCULATIONS ---
# 1. Calculate TOTAL Domestic Needed (2-Day Reserve)
lpcd_val = {"Residential (Apartments)": 135, "Office/Commercial": 45, "Hotel": 180, "Educational": 45}[b_type]
total_dom_req = occupants * lpcd_val * 2 

# 2. Calculate TOTAL Fire Needed (NBC Table 7)
def get_fire_min(h, area):
    if h <= 15:
        return (50000, 5000) if area > 250 else (0, 5000)
    elif 15 < h <= 30:
        return (75000, 10000)
    return (100000, 20000)

min_ug_fire, min_oh_fire = get_fire_min(height, floor_area)
total_fire_req = min_ug_fire + min_oh_fire

# --- FLEXIBLE INPUT SECTION ---
st.subheader("⚙️ Manual Tank Capacity Allocation")
st.write(f"Configure your overhead tanks. The remaining balance will automatically be moved to the underground reservoir.")

col_in1, col_in2 = st.columns(2)

with col_in1:
    st.markdown(f"**Domestic Overhead (Roof)**")
    # Limit: You can't put more on the roof than the total 2-day requirement
    oh_dom_liters = st.number_input(f"Enter Liters (Max: {total_dom_req}L)", 
                                    min_value=2000, 
                                    max_value=int(total_dom_req), 
                                    value=int(total_dom_req * 0.4), 
                                    step=500,
                                    help="Increasing this reduces pump starts but increases roof weight.")
    ug_dom_liters = total_dom_req - oh_dom_liters

with col_in2:
    st.markdown(f"**Fire Fighting Overhead (Roof)**")
    # Limit: Must be at least the NBC minimum, but can't exceed the total fire requirement
    oh_fire_liters = st.number_input(f"Enter Liters (Min: {min_oh_fire}L)", 
                                     min_value=int(min_oh_fire), 
                                     max_value=int(total_fire_req), 
                                     value=int(min_oh_fire), 
                                     step=1000,
                                     help="The NBC requires a minimum static head on the roof for immediate pressure.")
    ug_fire_liters = total_fire_req - oh_fire_liters

# 3. Rainwater Calculation (Portable)
rwh_liters = max(((catchment * (rainfall/1000) * 0.8 * 1000) * 0.05), (catchment * 20))

# Final Totals
ug_combined_liters = ug_dom_liters + ug_fire_liters
total_roof_mt = (oh_dom_liters + oh_fire_liters) / 1000

st.divider()

# --- DASHBOARD DISPLAY ---
st.subheader("📤 Overhead Storage (Roof Slab Load)")

# Structural Warning logic
if total_roof_mt > 15:
    st.markdown(f"""<div class='roof-warning'>⚠️ WARNING: TOTAL ROOF LOAD IS {total_roof_mt:.2f} MT.<br>
    In Arunachal (Seismic Zone V), a load this high requires heavy column reinforcement to prevent building sway.</div>""", unsafe_allow_html=True)

c1, c2 = st.columns(2)
with c1:
    st.info(f"#### Tank 1: Domestic OH")
    st.metric("Volume", f"{math.ceil(oh_dom_liters)} L")
    st.markdown(f"📊 Weight: **{oh_dom_liters/1000:.2f} MT**")
with c2:
    st.error("#### Tank 2: Fire Fighting OH")
    st.metric("Volume", f"{math.ceil(oh_fire_liters)} L")
    st.markdown(f"📊 Weight: **{oh_fire_liters/1000:.2f} MT**")

st.divider()

st.subheader("📥 Ground Level / Underground Storage")
c3, c4 = st.columns(2)
with c3:
    st.success(f"#### Tank 3: Main UG Combined (RCC)")
    st.metric("Volume", f"{math.ceil(ug_combined_liters)} L")
    st.markdown(f"📊 Weight: **{ug_combined_liters/1000:.2f} MT**")
    st.caption(f"Includes: {math.ceil(ug_dom_liters)}L Dom + {math.ceil(ug_fire_liters)}L Fire")
with c4:
    st.warning("#### Tank 4: Rainwater (Portable)")
    st.metric("Volume", f"{math.ceil(rwh_liters)} L")
    st.markdown(f"📊 Weight: **{rwh_liters/1000:.2f} MT**")

st.divider()

# --- DIMENSIONS ---
st.subheader("📐 Construction Dimensions")
def get_dims(liters, d):
    if liters <= 0: return "N/A"
    side = math.sqrt((liters/1000)/d)
    return f"{side:.2f}m x {side:.2f}m x {d}m"

d1, d2, d3 = st.columns(3)
with d1:
    st.write("**OH Domestic Size**")
    st.code(get_dims(oh_dom_liters, 1.5))
with d2:
    st.write("**OH Fire Size**")
    st.code(get_dims(oh_fire_liters, 1.5))
with d3:
    st.write("**Main UG Size (RCC)**")
    st.code(get_dims(ug_combined_liters, 2.5))

# --- DUAL SUCTION CALCULATOR ---
st.divider()
st.subheader("⚓ Combined UG Tank: Suction Level Guide")
fire_depth = (ug_fire_liters / ug_combined_liters) * 2.5 if ug_combined_liters > 0 else 0
st.write(f"To protect the Fire Reserve in your combined {math.ceil(ug_combined_liters)}L tank:")
st.info(f"Place the Domestic Pump Suction Pipe at **{fire_depth + 0.2:.2f}m** from the tank floor. The Fire Pump pipe stays at the bottom.")

# --- REPORT ---
report = f"""
TANK ALLOCATION REPORT
----------------------
Building Type: {b_type}
Total Roof Load: {total_roof_mt:.2f} MT
Main UG Capacity: {math.ceil(ug_combined_liters)} L
Portable RWH Capacity: {math.ceil(rwh_liters)} L
"""
st.download_button("💾 Download Final Report", report, "Water_Tank_Pro_Report.txt")
