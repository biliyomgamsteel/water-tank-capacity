import streamlit as st
import math

# Page configuration
st.set_page_config(page_title="Arunachal Water & Fire Tank Calc", page_icon="💧", layout="wide")

# Custom CSS for styling
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stMetric { background-color: #ffffff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    </style>
    """, unsafe_content_ok=True)

st.title("🚰 Building Water Capacity Calculator")
st.markdown("Compliant with **NBC 2016** and **Arunachal Pradesh Building Bye-Laws**.")

# --- SIDEBAR INPUTS ---
with st.sidebar:
    st.header("🏢 Project Details")
    project_name = st.text_input("Project Name", "Residential Building A")
    occupancy = st.selectbox("Occupancy Type", ["Residential", "Office", "Hotel", "Educational"])
    
    st.subheader("👥 Occupancy & Area")
    occupants = st.number_input("Total Number of Residents/Users", min_value=1, value=20)
    height = st.number_input("Building Height (m)", min_value=0.0, value=12.5, help="Height from ground to terrace")
    floor_area = st.number_input("Typical Floor Area (sqm)", min_value=0.0, value=250.0)
    
    st.subheader("🌧️ Rainwater Harvesting")
    catchment = st.number_input("Rooftop Catchment Area (sqm)", min_value=0.0, value=150.0)
    rainfall = st.slider("Avg Annual Rainfall (mm)", 1000, 4000, 2500) # Arunachal avg is 2500mm

# --- LOGIC & CALCULATIONS ---

# 1. Domestic Water Calculation (NBC 2016)
lpcd_map = {"Residential": 135, "Office": 45, "Hotel": 180, "Educational": 45}
lpcd = lpcd_map.get(occupancy, 135)
domestic_daily = occupants * lpcd
# Storage for 2 days (Standard for hilly regions with supply fluctuations)
domestic_storage = domestic_daily * 2 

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
# Annual Potential = Area * Rainfall(m) * Runoff(0.8)
rwh_potential = catchment * (rainfall/1000) * 0.8 * 1000 
# Bye-law mandates storage of at least 20L/sqm of catchment or 5% of potential
rwh_storage_req = max((rwh_potential * 0.05), (catchment * 20))

# 4. Final Tank Allocations
total_oh = (domestic_storage * 0.33) + oh_fire
total_ug = (domestic_storage * 0.67) + ug_fire + rwh_storage_req

# --- DISPLAY INTERFACE ---

col1, col2, col3 = st.columns(3)
col1.metric("Daily Domestic Demand", f"{domestic_daily} L")
col2.metric("Total Overhead (OH)", f"{math.ceil(total_oh)} L")
col3.metric("Total Underground (UG)", f"{math.ceil(total_ug)} L")

st.divider()

# Tank Dimensions Logic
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
    st.write(f"Length: {l:.2f} m | Width: {w:.2f} m | Depth: {d:.2f} m")

with c2:
    st.success("**Underground Tank (RCC)**")
    l, w, d = calc_dims(total_ug, 2.5 if total_ug > 50000 else 1.8)
    st.write(f"Length: {l:.2f} m | Width: {w:.2f} m | Depth: {d:.2f} m")

# --- REPORT GENERATION ---
report_text = f"""
WATER CALCULATION REPORT - {project_name}
------------------------------------------
Occupancy: {occupancy} ({occupants} persons)
Building Height: {height} m

1. Domestic Requirement: {domestic_daily} Liters/Day
2. Fire Reserve (UG): {ug_fire} Liters
3. Fire Reserve (OH): {oh_fire} Liters
4. RWH Storage Req: {math.ceil(rwh_storage_req)} Liters

FINAL RECOMMENDATION:
- Total Overhead Tank: {math.ceil(total_oh)} Liters
- Total Underground Tank: {math.ceil(total_ug)} Liters

*Designed as per NBC 2016 and Arunachal Pradesh Building Bye-Laws.
"""

st.download_button("📩 Download Calculation Report", report_text, file_name="Water_Report.txt")

st.warning("⚠️ **Structural Note:** Arunachal is in **Seismic Zone V**. Ensure all tanks (especially overhead) are designed by a structural engineer to withstand high lateral earthquake loads.")
