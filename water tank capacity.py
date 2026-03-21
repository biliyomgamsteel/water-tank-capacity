import streamlit as st
import math

# Page configuration
st.set_page_config(page_title="Arunachal Tank Design Pro", page_icon="🏗️", layout="wide")

# Custom CSS
st.markdown("""
    <style>
    .main { background-color: #f8fafc; }
    div[data-testid="stMetricValue"] { font-size: 1.7rem; font-weight: 800; color: #1e3a8a; }
    .stNumberInput { margin-bottom: 5px; }
    .focus-box { background-color: #ffffff; padding: 25px; border-radius: 15px; border: 1px solid #e2e8f0; box-shadow: 0 4px 6px rgba(0,0,0,0.05); }
    .roof-warning { color: #b91c1c; font-weight: bold; background-color: #fee2e2; padding: 15px; border-radius: 8px; border: 1px solid #f87171; margin-bottom: 20px; }
    </style>
    """, unsafe_allow_html=True)

st.title("🏙️ Professional 4-Tank Project Manager")
st.caption("Integrated Design, Distribution & BOQ for Arunachal Pradesh")

# --- SIDEBAR: INPUTS & MARKET RATES ---
with st.sidebar:
    st.header("🏢 1. Building Specs")
    b_type = st.selectbox("Building Type", ["Residential (Apartments)", "Office/Commercial", "Hotel", "Educational"])
    occupants = st.number_input("Total Design Population", min_value=1, value=60)
    height = st.number_input("Building Height (m)", min_value=0.0, value=16.0)
    floor_area = st.number_input("Typical Floor Area (sqm)", min_value=0.0, value=400.0)
    
    st.header("🌧️ 2. Rainwater Harvesting")
    catchment = st.number_input("Rooftop Area (sqm)", min_value=0.0, value=250.0)
    rainfall = st.slider("Annual Rainfall (mm)", 1000, 4000, 2500)

    st.header("💰 3. Market Rates (Arunachal)")
    rate_cement = st.number_input("Cement (per Bag) ₹", value=550)
    rate_sand = st.number_input("Sand (per m³) ₹", value=1800)
    rate_aggregate = st.number_input("Aggregate/Shingle (per m³) ₹", value=2200)
    rate_steel = st.number_input("Steel (per kg) ₹", value=78)
    rate_labor = st.number_input("Labor & Shuttering (per m³ concrete) ₹", value=4500)

# --- ENGINE: CAPACITY CALCULATIONS ---
lpcd_val = {"Residential (Apartments)": 135, "Office/Commercial": 45, "Hotel": 180, "Educational": 45}[b_type]
total_dom_req = occupants * lpcd_val * 2 

def get_fire_min(h, area):
    if h <= 15:
        return (50000, 5000) if area > 250 else (0, 5000)
    elif 15 < h <= 30:
        return (75000, 10000)
    return (100000, 20000)

min_ug_fire, min_oh_fire = get_fire_min(height, floor_area)
total_fire_req = min_ug_fire + min_oh_fire

# --- GLOBAL ALLOCATION SECTION ---
st.subheader("⚙️ Step 1: Manual Capacity Allocation")
st.write("Distribute the total water requirement across your tanks:")
c_in1, c_in2 = st.columns(2)
with c_in1:
    oh_dom_liters = st.number_input(f"Domestic Overhead (Max: {total_dom_req}L)", min_value=2000, max_value=int(total_dom_req), value=int(total_dom_req*0.4), step=500)
    ug_dom_liters = total_dom_req - oh_dom_liters
with c_in2:
    oh_fire_liters = st.number_input(f"Fire Fighting Overhead (Min: {min_oh_fire}L)", min_value=int(min_oh_fire), max_value=int(total_fire_req), value=int(min_oh_fire), step=1000)
    ug_fire_liters = total_fire_req - oh_fire_liters

ug_combined_liters = ug_dom_liters + ug_fire_liters
rwh_liters = max(((catchment * (rainfall/1000) * 0.8 * 1000) * 0.05), (catchment * 20))
total_roof_mt = (oh_dom_liters + oh_fire_liters) / 1000

# --- ENGINE: BOQ CALCULATIONS ---
def calculate_boq(liters, depth, wall_thickness=0.2):
    if liters <= 0: return 0.0, 0.0, 0.0, 0.0, 0.0
    vol_m3 = liters / 1000
    side = math.sqrt(vol_m3 / depth)
    area_base_roof = 2 * (side * side)
    area_walls = 4 * (side * depth)
    total_conc_vol = (area_base_roof + area_walls) * wall_thickness
    cement_bags = total_conc_vol * 8.5 
    sand_m3 = total_conc_vol * 0.45
    agg_m3 = total_conc_vol * 0.90
    steel_kg = total_conc_vol * 105 
    return total_conc_vol, cement_bags, sand_m3, agg_m3, steel_kg

# Pre-calculate all BOQs for the summary
ug_q = calculate_boq(ug_combined_liters, 2.5, 0.20)
ohd_q = calculate_boq(oh_dom_liters, 1.5, 0.15)
ohf_q = calculate_boq(oh_fire_liters, 1.5, 0.15)

# --- NEW SECTION: TANK SELECTOR ---
st.divider()
st.subheader("🔍 Step 2: Individual Tank Analysis")
selected_tank = st.radio("Select which tank you are calculating for to see specific details:", 
                         ["Domestic Overhead (OH)", "Fire Fighting Overhead (OH)", "Main Underground (UG)", "Portable Rainwater (RWH)"],
                         horizontal=True)

# Logic to handle the selected tank's specific data
if selected_tank == "Domestic Overhead (OH)":
    curr_liters, curr_depth, curr_q = oh_dom_liters, 1.5, ohd_q
    curr_color = "blue"
elif selected_tank == "Fire Fighting Overhead (OH)":
    curr_liters, curr_depth, curr_q = oh_fire_liters, 1.5, ohf_q
    curr_color = "red"
elif selected_tank == "Main Underground (UG)":
    curr_liters, curr_depth, curr_q = ug_combined_liters, 2.5, ug_q
    curr_color = "green"
else: # Portable RWH
    curr_liters, curr_depth, curr_q = rwh_liters, 0, (0,0,0,0,0)
    curr_color = "orange"

with st.container():
    st.markdown(f"<div class='focus-box'>", unsafe_allow_html=True)
    st.write(f"### Detailed Specs: {selected_tank}")
    col_f1, col_f2, col_f3 = st.columns(3)
    
    col_f1.metric("Final Volume", f"{math.ceil(curr_liters)} L")
    col_f2.metric("Structural Load", f"{curr_liters/1000:.2f} MT")
    
    if curr_depth > 0:
        side = math.sqrt((curr_liters/1000)/curr_depth)
        col_f3.metric("Dimensions (LxWxD)", f"{side:.1f}m x {side:.1f}m x {curr_depth}m")
        
        st.write("#### Material BOQ for this Tank:")
        c_boq1, c_boq2, c_boq3, c_boq4 = st.columns(4)
        c_boq1.write(f"**Cement:** {math.ceil(curr_q[1])} Bags")
        c_boq2.write(f"**Sand:** {curr_q[2]:.2f} m³")
        c_boq3.write(f"**Aggregate:** {curr_q[3]:.2f} m³")
        c_boq4.write(f"**Steel:** {math.ceil(curr_q[4])} kg")
    else:
        col_f3.write("**Type:** Portable / PVC")
        st.info("Portable tanks do not require RCC BOQ calculation.")
    
    st.markdown("</div>", unsafe_allow_html=True)

# --- STEP 3: PROJECT OVERVIEW TABS ---
st.divider()
st.subheader("📋 Step 3: Full Project Summary")
tab_summary, tab_boq = st.tabs(["📊 Capacity Overview", "💰 Global BOQ & Cost"])

with tab_summary:
    if total_roof_mt > 15:
        st.markdown(f"<div class='roof-warning'>⚠️ ROOF LOAD ALERT: {total_roof_mt:.2f} MT on roof. Check column spacing.</div>", unsafe_allow_html=True)
    
    c_m1, c_m2, c_m3 = st.columns(3)
    c_m1.metric("Total Domestic", f"{math.ceil(total_dom_req)} L")
    c_m2.metric("Total Fire Reserve", f"{math.ceil(total_fire_req)} L")
    c_m3.metric("Portable RWH", f"{math.ceil(rwh_liters)} L")
    
    st.divider()
    st.info(f"⚓ **Plumbing Tip:** In the UG Tank, place the domestic suction at **{((ug_fire_liters/ug_combined_liters)*2.5)+0.2:.2f}m** height.")

with tab_boq:
    # Grand Totals
    g_cement = ohd_q[1] + ohf_q[1] + ug_q[1]
    g_sand = ohd_q[2] + ohf_q[2] + ug_q[2]
    g_agg = ohd_q[3] + ohf_q[3] + ug_q[3]
    g_steel = ohd_q[4] + ohf_q[4] + ug_q[4]
    g_conc = ohd_q[0] + ohf_q[0] + ug_q[0]
    
    g_total_cost = (g_cement*rate_cement) + (g_sand*rate_sand) + (g_agg*rate_aggregate) + (g_steel*rate_steel) + (g_conc*rate_labor)
    
    col_t1, col_t2 = st.columns([2, 1])
    with col_t1:
        st.table({
            "Material": ["Cement (Bags)", "Sand (m³)", "Aggregate (m³)", "Steel (kg)", "Labor/Shuttering"],
            "Total Quantity": [math.ceil(g_cement), f"{g_sand:.2f}", f"{g_agg:.2f}", math.ceil(g_steel), f"{g_conc:.2f} m³"],
            "Estimate (₹)": [f"{int(g_cement*rate_cement):,}", f"{int(g_sand*rate_sand):,}", f"{int(g_agg*rate_aggregate):,}", f"{int(g_steel*rate_steel):,}", f"{int(g_conc*rate_labor):,}"]
        })
    with col_t2:
        st.metric("GRAND TOTAL COST", f"₹ {math.ceil(g_total_cost):,}")
        st.caption("Includes all 3 RCC tanks.")

st.download_button("💾 Download Project Report", f"Total Project Cost: ₹{math.ceil(g_total_cost)}\nOH Load: {total_roof_mt}MT", "Project_Report.txt")
