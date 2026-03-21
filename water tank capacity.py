import streamlit as st
import math

# Page configuration
st.set_page_config(page_title="Arunachal Tank Design Pro", page_icon="🏗️", layout="wide")

# Custom CSS
st.markdown("""
    <style>
    .main { background-color: #f8fafc; }
    div[data-testid="stMetricValue"] { font-size: 1.7rem; font-weight: 800; color: #1e3a8a; }
    .stSlider { padding-top: 20px; }
    .heavy-load { color: #ef4444; font-weight: bold; font-size: 1.2rem; }
    </style>
    """, unsafe_allow_html=True)

st.title("🏙️ Flexible 4-Tank Water Distribution")
st.caption("Customizable Storage Distribution | NBC 2016 & Arunachal Building Bye-Laws")

# --- SIDEBAR: BUILDING & RWH ---
with st.sidebar:
    st.header("🏢 1. Building Specs")
    b_type = st.selectbox("Building Type", 
                          ["Residential (Apartments)", "Office/Commercial", "Hotel", "Educational"])
    occupants = st.number_input("Total Design Population", min_value=1, value=50)
    height = st.number_input("Building Height (m)", min_value=0.0, value=18.5)
    floor_area = st.number_input("Typical Floor Area (sqm)", min_value=0.0, value=450.0)
    
    st.header("🌧️ 2. Rainwater Harvesting")
    catchment = st.number_input("Rooftop Catchment Area (sqm)", min_value=0.0, value=250.0)
    rainfall = st.slider("Annual Rainfall (mm)", 1000, 4000, 2500)

# --- ENGINE: BASE CALCULATIONS ---
# Base Domestic
lpcd_val = {"Residential (Apartments)": 135, "Office/Commercial": 45, "Hotel": 180, "Educational": 45}[b_type]
total_domestic_needed = occupants * lpcd_val * 2 # 2-day total reserve

# Base Fire (NBC Minimums)
def get_fire_min(h, area):
    if h <= 15:
        return (50000, 5000) if area > 250 else (0, 5000)
    elif 15 < h <= 30:
        return (75000, 10000)
    return (100000, 20000)

min_ug_fire, min_oh_fire = get_fire_min(height, floor_area)
total_fire_needed = min_ug_fire + min_oh_fire

# --- FLEXIBLE DISTRIBUTION SECTION ---
st.subheader("⚙️ Adjust Storage Distribution (Overhead vs Underground)")
st.write("Use the sliders below to increase Overhead capacity to reduce pump frequency.")

col_slider1, col_slider2 = st.columns(2)

with col_slider1:
    # User decides % of Domestic to keep on roof
    dom_oh_percent = st.slider("Domestic Water on Roof (%)", 20, 80, 40, help="Higher % reduces pump starts but increases roof load.")
    oh_dom_liters = total_domestic_needed * (dom_oh_percent / 100)
    ug_dom_liters = total_domestic_needed - oh_dom_liters

with col_slider2:
    # User decides how much Fire water to keep on roof (Minimum is set by NBC)
    oh_fire_liters = st.number_input(f"Fire Water on Roof (Liters) - Min: {min_oh_fire}", 
                                     min_value=int(min_oh_fire), 
                                     value=int(min_oh_fire + 5000), step=1000)
    # The remainder of the total fire requirement stays underground
    ug_fire_liters = max(0, total_fire_needed - oh_fire_liters)

# Rainwater (Separate Portable)
rwh_liters = max(((catchment * (rainfall/1000) * 0.8 * 1000) * 0.05), (catchment * 20))

# --- FINAL METRICS ---
ug_total_liters = ug_dom_liters + ug_fire_liters
total_roof_mt = (oh_dom_liters + oh_fire_liters) / 1000

st.divider()

# --- DASHBOARD DISPLAY ---
st.subheader("📤 Overhead Tanks (Structural Roof Load)")
if total_roof_mt > 20:
    st.warning(f"⚠️ **High Roof Load:** {total_roof_mt:.2f} MT. Ensure columns are designed for Seismic Zone V.")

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

st.subheader("📥 Ground Level / Underground Tanks")
c3, c4 = st.columns(2)
with c3:
    st.success(f"#### Tank 3: Main UG Combined (RCC)")
    st.metric("Volume", f"{math.ceil(ug_total_liters)} L")
    st.markdown(f"📊 Weight: **{ug_total_liters/1000:.2f} MT**")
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
    st.code(get_dims(ug_total_liters, 2.5))

# --- REPORT ---
report = f"""
TECHNICAL WATER DESIGN REPORT
------------------------------
Building Type: {b_type} | Occupants: {occupants}
Roof Weight (Total): {total_roof_mt:.2f} MT
Ground Weight (Total): {ug_total_liters/1000:.2f} MT

DISTRIBUTION:
- Domestic: {dom_oh_percent}% Overhead / {100-dom_oh_percent}% Underground
- Fire: {oh_fire_liters}L Overhead / {ug_fire_liters}L Underground
- RWH: {math.ceil(rwh_liters)}L Portable
"""
st.download_button("💾 Download Structural Report", report, "Water_Distribution_Final.txt")
