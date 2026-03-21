import streamlit as st
import math

# Page configuration
st.set_page_config(page_title="Arunachal 4-Tank System", page_icon="🏗️", layout="wide")

# Custom Styling
st.markdown("""
    <style>
    .main { background-color: #f8fafc; }
    div[data-testid="stMetricValue"] { font-size: 1.6rem; font-weight: 800; color: #1e40af; }
    .stAlert { border-radius: 10px; }
    .report-box { background-color: #ffffff; padding: 20px; border-radius: 10px; border: 1px solid #e2e8f0; }
    </style>
    """, unsafe_allow_html=True)

st.title("🏙️ Professional 4-Tank Distribution System")
st.caption("Engineered for Arunachal Pradesh | NBC 2016 Compliant")

# --- SIDEBAR: INPUTS ---
with st.sidebar:
    st.header("📍 Building Specs")
    occupants = st.number_input("Total Occupants", min_value=1, value=40)
    height = st.number_input("Building Height (m)", min_value=0.0, value=16.0)
    floor_area = st.number_input("Floor Area (sqm)", min_value=0.0, value=350.0)
    
    st.header("🌧️ Rainwater Harvesting")
    catchment = st.number_input("Rooftop Area (sqm)", min_value=0.0, value=200.0)
    rainfall = st.slider("Annual Rainfall (mm)", 1000, 4000, 2500)

# --- CALCULATIONS ---

# 1. Domestic Split (Total = 135 LPCD * 2 Days)
total_domestic = occupants * 135 * 2
oh_dom_liters = total_domestic * 0.33
ug_dom_liters = total_domestic * 0.67

# 2. Fire Split (NBC Table 7)
def get_fire_specs(h, area):
    if h <= 15:
        return (50000, 5000) if area > 250 else (0, 5000)
    elif 15 < h <= 30:
        return (75000, 10000)
    else:
        return (100000, 20000)

ug_fire_liters, oh_fire_liters = get_fire_specs(height, floor_area)

# 3. Rainwater (Separate Portable Tank)
rwh_potential = catchment * (rainfall/1000) * 0.8 * 1000
rwh_storage_liters = max((rwh_potential * 0.05), (catchment * 20))

# 4. Final Combined Underground (Domestic + Fire ONLY)
ug_total_liters = ug_dom_liters + ug_fire_liters

# --- UI: DASHBOARD ---

st.subheader("📤 Overhead Tanks (On Roof Slab)")
col1, col2 = st.columns(2)
with col1:
    st.info("#### Tank 1: Domestic OH")
    st.metric("Volume", f"{math.ceil(oh_dom_liters)} L")
    st.markdown(f"⚖️ Weight: **{oh_dom_liters/1000:.2f} MT**")
with col2:
    st.error("#### Tank 2: Fire OH")
    st.metric("Volume", f"{math.ceil(oh_fire_liters)} L")
    st.markdown(f"⚖️ Weight: **{oh_fire_liters/1000:.2f} MT**")

st.divider()

st.subheader("📥 Ground Level / Underground Tanks")
col3, col4 = st.columns(2)
with col3:
    st.success(f"#### Tank 3: Main UG (RCC)")
    st.metric("Volume", f"{math.ceil(ug_total_liters)} L")
    st.markdown(f"⚖️ Weight: **{ug_total_liters/1000:.2f} MT**")
    st.caption(f"Includes: {math.ceil(ug_dom_liters)}L Dom + {ug_fire_liters}L Fire")
with col4:
    st.warning("#### Tank 4: RWH (Portable)")
    st.metric("Volume", f"{math.ceil(rwh_storage_liters)} L")
    st.markdown(f"⚖️ Weight: **{rwh_storage_liters/1000:.2f} MT**")
    st.caption("Separate Tank for Gardening/External Use")

st.divider()

# --- TANK DIMENSIONS ---
st.subheader("📐 Suggested Dimensions")
d1, d2, d3 = st.columns(3)

def dims(liters, depth):
    if liters <= 0: return "N/A"
    side = math.sqrt((liters/1000)/depth)
    return f"{side:.2f}m x {side:.2f}m x {depth}m"

with d1:
    st.write("**Domestic OH Size**")
    st.code(dims(oh_dom_liters, 1.2))
with d2:
    st.write("**Main UG RCC Size**")
    st.code(dims(ug_total_liters, 2.5))
with d3:
    st.write("**RWH Portable Size**")
    st.code(f"Approx {math.ceil(rwh_storage_liters/1000)} x 1000L Sintex Tanks")

st.divider()

# --- TECH SUMMARY ---
report = f"""
TANK DISTRIBUTION REPORT
------------------------
1. OH Domestic: {math.ceil(oh_dom_liters)}L ({oh_dom_liters/1000:.2f} MT)
2. OH Fire:     {math.ceil(oh_fire_liters)}L ({oh_fire_liters/1000:.2f} MT)
3. UG Combined: {math.ceil(ug_total_liters)}L ({ug_total_liters/1000:.2f} MT)
4. RWH Portable:{math.ceil(rwh_storage_liters)}L ({rwh_storage_liters/1000:.2f} MT)

TOTAL STRUCTURAL LOAD ON ROOF: {(oh_dom_liters + oh_fire_liters)/1000:.2f} MT
"""
st.download_button("💾 Download Report", report, "3_Tank_Distribution.txt")
