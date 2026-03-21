import streamlit as st
import math

# Page configuration
st.set_page_config(page_title="Arunachal Water & Fire Tank Calc", page_icon="💧", layout="wide")

# Corrected CSS for styling
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    div[data-testid="stMetricValue"] { font-size: 1.8rem; color: #007bff; }
    </style>
    """, unsafe_allow_html=True)

st.title("🚰 Building Water Capacity Calculator")
st.markdown("Compliant with **NBC 2016** and **Arunachal Pradesh Building Bye-Laws**.")

# --- SIDEBAR INPUTS ---
with st.sidebar:
    st.header("🏢 Project Details")
    project_name = st.text_input("Project Name", "Residential Building A")
    occupancy = st.selectbox("Occupancy Type", ["Residential", "Office", "Hotel", "Educational"])
    
    st.subheader("👥 Occupancy & Area")
    occupants = st.number_input("Total Number of Residents/Users", min_value=1, value=20)
    height = st.number_input("Building Height (m)", min_value=0.0, value=12.5)
    floor_area = st.number_input("Typical Floor Area (sqm)", min_value=0.0, value=250.0)
    
    st.subheader("🌧️ Rainwater Harvesting")
    catchment = st.number_input("Rooftop Catchment Area (sqm)", min_value=0.0, value=150.0)
    # Arunachal rainfall slider
    rainfall = st.slider("Avg Annual Rainfall (mm)", 1000, 4000, 2500)

# --- LOGIC & CALCULATIONS ---

# 1. Domestic Water Calculation (NBC 2016)
lpcd_map = {"Residential": 135, "Office": 45, "Hotel": 180, "Educational": 45}
lpcd = lpcd_map.get(occupancy, 135)
domestic_daily = occupants * lpcd
domestic_storage = domestic_daily * 2 # 2-day backup

# 2. Fire Fighting (NBC Part 4, Table 7)
ug_fire, oh_fire = 0, 0
if height <= 15:
    if floor_area <= 250: 
        ug_fire, oh_fire = 0, 5000
    else: 
        ug_fire, oh_fire = 50000, 5000
elif 15 < height <= 30:
    ug_fire, oh_fire = 75000, 10000
elif 30 < height <= 45:
    ug_fire, oh_fire = 100000, 20000
else:
    ug_fire, oh_fire = 200000, 20000

# 3. Rainwater Harvesting (Arunachal Bye-Laws)
rwh_potential = catchment * (rainfall/1000) * 0.8 * 1000 
rwh_storage_req = max((rwh_potential * 0.05), (catchment * 20))

# 4. Final Tank Totals
total_oh = (domestic_storage * 0.33) + oh_fire
total_ug = (domestic_storage * 0.67) + ug_fire + rwh_storage_req

# --- DISPLAY INTERFACE ---

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Daily Domestic Demand", f"{domestic_daily} L")
with col2:
    st.metric("Total Overhead (OH)", f"{math.ceil(total_oh)} L")
with col3:
    st.metric("Total Underground (UG)", f"{math.ceil(total_ug)} L")

st.divider()

# --- TANK DIMENSIONS ---
st.subheader("📐 Suggested Tank Dimensions")
c1, c2 = st.columns(2)

def calc_dims(liters, depth_fix):
    m3 = liters / 1000
    area = m3 / depth_fix
    side = math.sqrt(area)
    return side, side, depth_fix

with c1:
    st.info("**Overhead Tank (RCC/Plastic)**")
    l, w, d = calc_dims(total_oh, 1.5)
    st.write(f"**Size:** {l:.2f}m (L) x {w:.2f}m (W) x {d:.2f}m (D)")

with c2:
    st.success("**Underground Tank (RCC)**")
    ug_depth = 2.5 if total_ug > 50000 else 1.8
    l, w, d = calc_dims(total_ug, ug_depth)
    st.write(f"**Size:** {l:.2f}m (L) x {w:.2f}m (W) x {d:.2f}m (D)")

# --- REPORT GENERATION ---
report_text = f"""
WATER CALCULATION REPORT - {project_name}
------------------------------------------
Occupancy: {occupancy}
Total Occupants: {occupants}
Building Height: {height} m

1. Domestic Requirement: {domestic_daily} L/Day
2. Fire Reserve (UG): {ug_fire} L
3. Fire Reserve (OH): {oh_fire} L
4. RWH Storage Mandatory: {math.ceil(rwh_storage_req)} L

FINAL RECOMMENDATION:
- Overhead Tank Capacity: {math.ceil(total_oh)} Liters
- Underground Tank Capacity: {math.ceil(total_ug)} Liters

*Calculated as per NBC 2016 and Arunachal Pradesh Building Bye-Laws.
"""

st.download_button("📩 Download PDF Report", report_text, file_name="Water_Tank_Report.txt")

st.warning("⚠️ **Note:** Arunachal is in Seismic Zone V. Ensure structural design accounts for seismic loads.")
