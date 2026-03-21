import streamlit as st
import math

# Page configuration
st.set_page_config(page_title="Arunachal Tank Design & BOQ Pro", page_icon="🏗️", layout="wide")

# Custom CSS - simplified for better compatibility
st.markdown("""
    <style>
    .main { background-color: #f8fafc; }
    div[data-testid="stMetricValue"] { font-size: 1.7rem; font-weight: 800; color: #1e3a8a; }
    .stNumberInput { margin-bottom: 5px; }
    /* Native looking box for BOQ */
    .stTable { background-color: #ffffff; border-radius: 10px; }
    .roof-warning { color: #b91c1c; font-weight: bold; background-color: #fee2e2; padding: 15px; border-radius: 8px; border: 1px solid #f87171; margin-bottom: 20px; }
    </style>
    """, unsafe_allow_html=True)

st.title("🏙️ 4-Tank System: Design, BOQ & Costing")
st.caption("Integrated Engineering Tool for Arunachal Pradesh | NBC 2016 & IS 3370 Compliant")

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

# --- USER INPUTS FOR DISTRIBUTION ---
st.subheader("⚙️ Manual Tank Capacity Allocation")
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

# --- ENGINE: BOQ CALCULATIONS (IS 3370 Standard) ---
def calculate_boq(liters, depth, wall_thickness=0.2):
    if liters <= 0: return 0.0, 0.0, 0.0, 0.0, 0.0
    vol_m3 = liters / 1000
    side = math.sqrt(vol_m3 / depth)
    # RCC Volume: Base + Roof + 4 Walls
    area_base_roof = 2 * (side * side)
    area_walls = 4 * (side * depth)
    total_conc_vol = (area_base_roof + area_walls) * wall_thickness
    
    cement_bags = total_conc_vol * 8.5 
    sand_m3 = total_conc_vol * 0.45
    agg_m3 = total_conc_vol * 0.90
    steel_kg = total_conc_vol * 105 
    return total_conc_vol, cement_bags, sand_m3, agg_m3, steel_kg

ug_conc, ug_cem, ug_sand, ug_agg, ug_steel = calculate_boq(ug_combined_liters, 2.5, 0.20)
oh_dom_conc, oh_dom_cem, oh_dom_sand, oh_dom_agg, oh_dom_steel = calculate_boq(oh_dom_liters, 1.5, 0.15)
oh_fire_conc, oh_fire_cem, oh_fire_sand, oh_fire_agg, oh_fire_steel = calculate_boq(oh_fire_liters, 1.5, 0.15)

total_cement = ug_cem + oh_dom_cem + oh_fire_cem
total_sand = ug_sand + oh_dom_sand + oh_fire_sand
total_agg = ug_agg + oh_dom_agg + oh_fire_agg
total_steel = ug_steel + oh_dom_steel + oh_fire_steel
total_conc_vol = ug_conc + oh_dom_conc + oh_fire_conc

# --- UI: FINAL DASHBOARD TABS ---
tab1, tab2 = st.tabs(["📊 Capacity & Weight", "💰 BOQ & Cost Estimation"])

with tab1:
    if total_roof_mt > 15:
        st.markdown(f"<div class='roof-warning'>⚠️ HIGH ROOF LOAD: {total_roof_mt:.2f} MT. Requires heavy column reinforcement.</div>", unsafe_allow_html=True)
    
    st.subheader("Overhead (Roof) Tanks")
    colA, colB = st.columns(2)
    colA.metric("OH Domestic", f"{math.ceil(oh_dom_liters)} L", f"{oh_dom_liters/1000:.1f} MT")
    colB.metric("OH Fire", f"{math.ceil(oh_fire_liters)} L", f"{oh_fire_liters/1000:.1f} MT")

    st.subheader("Ground & Portable Tanks")
    colC, colD = st.columns(2)
    colC.success(f"#### Tank 3: Main UG (RCC)")
    colC.metric("Volume", f"{math.ceil(ug_combined_liters)} L", f"{ug_combined_liters/1000:.1f} MT")
    colD.warning(f"#### Tank 4: Rainwater (Portable)")
    colD.metric("Volume", f"{math.ceil(rwh_liters)} L", f"{rwh_liters/1000:.1f} MT")

    st.divider()
    st.subheader("⚓ Combined UG Tank: Dual Suction Guide")
    fire_depth = (ug_fire_liters / ug_combined_liters) * 2.5 if ug_combined_liters > 0 else 0
    st.info(f"Place Domestic Pump Suction Pipe at **{fire_depth + 0.2:.2f}m** from the base.")

with tab2:
    st.subheader("Bill of Quantities (RCC M25 Grade)")
    
    # Material Cost Calculations
    cost_cem = total_cement * rate_cement
    cost_sand = total_sand * rate_sand
    cost_agg = total_agg * rate_aggregate
    cost_steel = total_steel * rate_steel
    cost_lab = total_conc_vol * rate_labor
    grand_total = cost_cem + cost_sand + cost_agg + cost_steel + cost_lab

    col_table, col_summary = st.columns([2, 1])
    
    with col_table:
        st.write("### 🧱 Material Breakdown")
        boq_data = {
            "Material": ["Cement (Bags)", "Sand (m³)", "Aggregate (m³)", "Steel (kg)", "Labor & Shuttering"],
            "Quantity": [f"{math.ceil(total_cement)}", f"{total_sand:.2f}", f"{total_agg:.2f}", f"{math.ceil(total_steel)}", f"{total_conc_vol:.2f} m³"],
            "Estimated Cost (₹)": [f"{int(cost_cem):,}", f"{int(cost_sand):,}", f"{int(cost_agg):,}", f"{int(cost_steel):,}", f"{int(cost_lab):,}"]
        }
        st.table(boq_data)

    with col_summary:
        st.metric("Total Project Cost", f"₹ {math.ceil(grand_total):,}")
        st.divider()
        st.write("**Quick Dimensions:**")
        st.caption(f"Main UG: {math.sqrt((ug_combined_liters/1000)/2.5):.2f}m x {math.sqrt((ug_combined_liters/1000)/2.5):.2f}m")
        st.caption(f"Total Concrete: {total_conc_vol:.2f} m³")

st.divider()
st.download_button("💾 Download Full BOQ & Design Report", 
                   f"BOQ Report\nTotal Cost: ₹{math.ceil(grand_total)}\nConcrete: {total_conc_vol:.2f}m3", 
                   "Full_Project_Report.txt")
