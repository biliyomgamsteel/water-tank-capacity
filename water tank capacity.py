import streamlit as st
import math

# 1. Page Configuration
st.set_page_config(page_title="Arunachal Tank Design Pro", page_icon="🏗️", layout="wide")

# Custom CSS for UI
st.markdown("""
    <style>
    .main { background-color: #f8fafc; }
    div[data-testid="stMetricValue"] { font-size: 1.6rem; font-weight: 800; color: #1e3a8a; }
    .stNumberInput { margin-bottom: 5px; }
    .roof-warning { color: #b91c1c; font-weight: bold; background-color: #fee2e2; padding: 15px; border-radius: 8px; border: 1px solid #f87171; margin-bottom: 20px; }
    .extra-benefit { background-color: #f0fdf4; padding: 15px; border-radius: 8px; border: 1px solid #bbf7d0; color: #166534; }
    </style>
    """, unsafe_allow_html=True)

st.title("🏙️ 3-Tank System: Domestic & Fire Fighting")
st.caption("Requirement met by Core Tanks only | RWH treated as Extra Benefit")

# --- 2. SIDEBAR INPUTS ---
with st.sidebar:
    st.header("🏢 1. Building Specs")
    b_type = st.selectbox("Building Type", ["Residential (Apartments)", "Office/Commercial", "Hotel", "Educational"])
    occupants = st.number_input("Total Design Population", min_value=1, value=60)
    height = st.number_input("Building Height (m)", min_value=0.0, value=16.0)
    floor_area = st.number_input("Typical Floor Area (sqm)", min_value=0.0, value=400.0)
    
    st.header("🌧️ 2. Rainwater (Extra Benefit)")
    catchment = st.number_input("Rooftop Area (sqm)", min_value=0.0, value=250.0)
    rainfall = st.slider("Annual Rainfall (mm)", 1000, 4000, 2500)

    st.header("💰 3. Market Rates (Arunachal)")
    rate_cement = st.number_input("Cement (per Bag) ₹", value=550)
    rate_sand = st.number_input("Sand (per m³) ₹", value=1800)
    rate_agg = st.number_input("Aggregate (per m³) ₹", value=2200)
    rate_steel = st.number_input("Steel (per kg) ₹", value=78)
    rate_labor = st.number_input("Labor (per m³ concrete) ₹", value=4500)

# --- 3. CORE CALCULATIONS ---

# Base Requirements
lpcd_val = {"Residential (Apartments)": 135, "Office/Commercial": 45, "Hotel": 180, "Educational": 45}[b_type]
total_dom_req = occupants * lpcd_val * 2 

def get_fire_min(h, area):
    if h <= 15: return (50000, 5000) if area > 250 else (0, 5000)
    elif 15 < h <= 30: return (75000, 10000)
    return (100000, 20000)

min_ug_fire, min_oh_fire = get_fire_min(height, floor_area)
total_fire_req = min_ug_fire + min_oh_fire

# Manual Allocation UI
st.subheader("⚙️ Manual Tank Capacity Allocation")
st.write("Determine how much to store on the roof. Balance will move to the Underground (UG) tank.")
c_in1, c_in2 = st.columns(2)
with c_in1:
    oh_dom_liters = st.number_input(f"Domestic Overhead (Max: {total_dom_req}L)", min_value=1000, max_value=int(total_dom_req), value=int(total_dom_req*0.4), step=500)
    ug_dom_liters = total_dom_req - oh_dom_liters
with c_in2:
    oh_fire_liters = st.number_input(f"Fire Fighting Overhead (Min: {min_oh_fire}L)", min_value=int(min_oh_fire), max_value=int(total_fire_req), value=int(min_oh_fire), step=500)
    ug_fire_liters = total_fire_req - oh_fire_liters

# Final Core Tank Volume
ug_combined_liters = ug_dom_liters + ug_fire_liters
total_roof_mt = (oh_dom_liters + oh_fire_liters) / 1000

# RWH as Extra Benefit (Not in UG Tank)
rwh_potential = catchment * (rainfall/1000) * 0.8 * 1000

# Dimensions & BOQ Engine
def get_dims_str(liters, d):
    if liters <= 0: return "N/A"
    side = math.sqrt((liters/1000) / d)
    return f"{side:.2f}m x {side:.2f}m x {d}m"

def calculate_boq(liters, depth, wall_thickness=0.2):
    if liters <= 0: return 0.0, 0.0, 0.0, 0.0, 0.0
    vol_m3 = liters / 1000
    side = math.sqrt(vol_m3 / depth)
    area_rcc = (2 * (side * side)) + (4 * (side * depth))
    total_conc = area_rcc * wall_thickness
    return total_conc, total_conc*8.5, total_conc*0.45, total_conc*0.90, total_conc*105

# Process BOQ
ug_q = calculate_boq(ug_combined_liters, 2.5, 0.20)
ohd_q = calculate_boq(oh_dom_liters, 1.5, 0.15)
ohf_q = calculate_boq(oh_fire_liters, 1.5, 0.15)

grand_total_conc = ug_q[0] + ohd_q[0] + ohf_q[0]
grand_total_cost = (ug_q[1]+ohd_q[1]+ohf_q[1])*rate_cement + \
                   (ug_q[2]+ohd_q[2]+ohf_q[2])*rate_sand + \
                   (ug_q[3]+ohd_q[3]+ohf_q[3])*rate_agg + \
                   (ug_q[4]+ohd_q[4]+ohf_q[4])*rate_steel + \
                   grand_total_conc * rate_labor

# --- 4. UI: TABS ---
tab1, tab2 = st.tabs(["📊 Capacity, Weight & Size", "💰 BOQ & Cost Estimation"])

with tab1:
    if total_roof_mt > 15:
        st.markdown(f"<div class='roof-warning'>⚠️ HIGH ROOF LOAD: {total_roof_mt:.2f} MT. Columns require M30 Concrete.</div>", unsafe_allow_html=True)
    
    st.subheader("Core Tank Requirements")
    cA, cB, cC = st.columns(3)
    with cA:
        st.metric("OH Domestic", f"{math.ceil(oh_dom_liters)} L", f"{oh_dom_liters/1000:.1f} MT")
        st.caption(f"**Size:** {get_dims_str(oh_dom_liters, 1.5)}")
    with cB:
        st.metric("OH Fire", f"{math.ceil(oh_fire_liters)} L", f"{oh_fire_liters/1000:.1f} MT")
        st.caption(f"**Size:** {get_dims_str(oh_fire_liters, 1.5)}")
    with cC:
        st.metric("UG Combined", f"{math.ceil(ug_combined_liters)} L", f"{ug_combined_liters/1000:.1f} MT")
        st.caption(f"**Size:** {get_dims_str(ug_combined_liters, 2.5)}")
    
    st.divider()
    st.markdown(f"""
    <div class='extra-benefit'>
    <strong>🌿 Extra Benefit:</strong> Your rooftop has the potential to harvest <strong>{math.ceil(rwh_potential):,} Liters</strong> 
    of water annually. This can be stored in separate portable tanks for auxiliary use.
    </div>
    """, unsafe_allow_html=True)
    
    st.divider()
    fire_dep = (ug_fire_liters / ug_combined_liters) * 2.5 if ug_combined_liters > 0 else 0
    st.info(f"⚓ **Suction Tip:** Set Domestic Intake at **{fire_dep + 0.2:.2f}m** from the base in the UG tank to lock the Fire Reserve.")

with tab2:
    st.subheader("Cost Breakdown & Materials")
    view_mode = st.selectbox("Select Calculation View:", ["Total Project", "Domestic OH Tank Only", "Fire Fighting OH Tank Only", "Main UG Combined Tank Only"])
    
    if view_mode == "Total Project":
        c, s, a, stl, conc = (ug_q[1]+ohd_q[1]+ohf_q[1]), (ug_q[2]+ohd_q[2]+ohf_q[2]), (ug_q[3]+ohd_q[3]+ohf_q[3]), (ug_q[4]+ohd_q[4]+ohf_q[4]), grand_total_conc
    elif view_mode == "Domestic OH Tank Only":
        conc, c, s, a, stl = ohd_q
    elif view_mode == "Fire Fighting OH Tank Only":
        conc, c, s, a, stl = ohf_q
    else:
        conc, c, s, a, stl = ug_q

    cost_cem, cost_sand, cost_agg, cost_stl, cost_lab = c*rate_cement, s*rate_sand, a*rate_agg, stl*rate_steel, conc*rate_labor
    selection_total = cost_cem + cost_sand + cost_agg + cost_stl + cost_lab

    tcol1, tcol2 = st.columns([2, 1])
    with tcol1:
        st.write(f"### 🧱 {view_mode}")
        st.table({
            "Material": ["Cement (Bags)", "Sand (m³)", "Aggregate (m³)", "Steel (kg)", "Labor/Shuttering"],
            "Quantity": [f"{math.ceil(c)}", f"{s:.2f}", f"{a:.2f}", f"{math.ceil(stl)}", f"{conc:.2f} m³"],
            "Estimated Cost (₹)": [f"{int(cost_cem):,}", f"{int(cost_sand):,}", f"{int(cost_agg):,}", f"{int(cost_stl):,}", f"{int(cost_lab):,}"]
        })
    with tcol2:
        st.metric("Selection Total", f"₹ {math.ceil(selection_total):,}")
        if view_mode != "Total Project":
            st.metric("Grand Total (All)", f"₹ {math.ceil(grand_total_cost):,}")

st.divider()
st.download_button("💾 Export Project Report", f"Total Project Cost: ₹{int(grand_total_cost)}", "Tank_Design_Report.txt")
