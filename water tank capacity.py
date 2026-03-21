import streamlit as st
import math

# Page configuration
st.set_page_config(page_title="Arunachal Tank Design & BOQ Pro", page_icon="🏗️", layout="wide")

# Custom CSS
st.markdown("""
    <style>
    .main { background-color: #f8fafc; }
    div[data-testid="stMetricValue"] { font-size: 1.6rem; font-weight: 800; color: #1e3a8a; }
    .stNumberInput { margin-bottom: 5px; }
    .roof-warning { color: #b91c1c; font-weight: bold; background-color: #fee2e2; padding: 15px; border-radius: 8px; border: 1px solid #f87171; margin-bottom: 20px; }
    .dim-label { font-size: 0.9rem; color: #64748b; font-weight: bold; }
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
    rate_aggregate = st.number_input("Aggregate (per m³) ₹", value=2200)
    rate_steel = st.number_input("Steel (per kg) ₹", value=78)
    rate_labor = st.number_input("Labor & Shuttering (per m³ concrete) ₹", value=4500)

# --- ENGINE: CALCULATIONS ---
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

# Helper function for Dimensions
def get_dims_str(liters, d):
    if liters <= 0: return "N/A"
    m3 = liters / 1000
    side = math.sqrt(m3 / d)
    return f"{side:.2f}m x {side:.2f}m x {d}m"

# --- ENGINE: BOQ CALCULATIONS ---
def calculate_boq(liters, depth, wall_thickness=0.2):
    if liters <= 0: return 0.0, 0.0, 0.0, 0.0, 0.0
    vol_m3 = liters / 1000
    side = math.sqrt(vol_m3 / depth)
    area_br = 2 * (side * side)
    area_w = 4 * (side * depth)
    total_conc = (area_br + area_w) * wall_thickness
    return total_conc, total_conc*8.5, total_conc*0.45, total_conc*0.90, total_conc*105

ug_q = calculate_boq(ug_combined_liters, 2.5, 0.20)
ohd_q = calculate_boq(oh_dom_liters, 1.5, 0.15)
ohf_q = calculate_boq(oh_fire_liters, 1.5, 0.15)

g_cem = ug_q[1] + ohd_q[1] + ohf_q[1]
g_sand = ug_q[2] + ohd_q[2] + ohf_q[2]
g_agg = ug_q[3] + ohd_q[3] + ohf_q[3]
g_steel = ug_q[4] + ohd_q[4] + ohf_q[4]
g_conc = ug_q[0] + ohd_q[0] + ohf_q[0]

# --- UI: MAIN TABS ---
tab1, tab2 = st.tabs(["📊 Capacity & Weight", "💰 BOQ & Cost Estimation"])

with tab1:
    if total_roof_mt > 15:
        st.markdown(f"<div class='roof-warning'>⚠️ HIGH ROOF LOAD: {total_roof_mt:.2f} MT. Check structural joints.</div>", unsafe_allow_html=True)
    
    st.subheader("Final Capacities & Dimensions")
    colA, colB, colC, colD = st.columns(4)
    
    with colA:
        st.metric("OH Domestic", f"{math.ceil(oh_dom_liters)} L", f"{oh_dom_liters/1000:.1f} MT")
        st.markdown(f"<span class='dim-label'>Size (LxBxH):</span><br>`{get_dims_str(oh_dom_liters, 1.5)}`", unsafe_allow_html=True)
        
    with colB:
        st.metric("OH Fire", f"{math.ceil(oh_fire_liters)} L", f"{oh_fire_liters/1000:.1f} MT")
        st.markdown(f"<span class='dim-label'>Size (LxBxH):</span><br>`{get_dims_str(oh_fire_liters, 1.5)}`", unsafe_allow_html=True)
        
    with colC:
        st.metric("UG Combined", f"{math.ceil(ug_combined_liters)} L", f"{ug_combined_liters/1000:.1f} MT")
        st.markdown(f"<span class='dim-label'>Size (LxBxH):</span><br>`{get_dims_str(ug_combined_liters, 2.5)}`", unsafe_allow_html=True)

    with colD:
        st.metric("Portable RWH", f"{math.ceil(rwh_liters)} L", f"{rwh_liters/1000:.1f} MT")
        st.markdown(f"<span class='dim-label'>Type:</span><br>Portable Poly / PVC", unsafe_allow_html=True)
    
    st.divider()
    fire_depth = (ug_fire_liters / ug_combined_liters) * 2.5 if ug_combined_liters > 0 else 0
    st.info(f"⚓ **Suction Guide:** Place Domestic Suction at **{fire_depth + 0.2:.2f}m** height in the UG Tank to lock the Fire Reserve.")

with tab2:
    st.subheader("Bill of Quantities (RCC M25 Grade)")
    view_mode = st.selectbox("Select View Mode:", ["Total Project", "Domestic OH Tank", "Fire Fighting OH Tank", "Main UG Combined Tank"])
    
    if view_mode == "Total Project":
        c, s, a, stl, conc = g_cem, g_sand, g_agg, g_steel, g_conc
    elif view_mode == "Domestic OH Tank":
        conc, c, s, a, stl = ohd_q
    elif view_mode == "Fire Fighting OH Tank":
        conc, c, s, a, stl = ohf_q
    else: # Main UG
        conc, c, s, a, stl = ug_q

    cost_cem = c * rate_cement
    cost_sand = s * rate_sand
    cost_agg = a * rate_aggregate
    cost_steel = stl * rate_steel
    cost_lab = conc * rate_labor
    sel_total = cost_cem + cost_sand + cost_agg + cost_steel + cost_lab

    col_t1, col_t2 = st.columns([2, 1])
    with col_t1:
        st.write(f"### 🧱 {view_mode} Breakdown")
        st.table({
            "Material": ["Cement (Bags)", "Sand (m³)", "Aggregate (m³)", "Steel (kg)", "Labor/Shuttering"],
            "Quantity": [math.ceil(c), f"{s:.2f}", f"{a:.2f}", math.ceil(stl), f"{conc:.2f} m³"],
            "Estimate (₹)": [f"{int(cost_cem):,}", f"{int(cost_sand):,}", f"{int(cost_agg):,}", f"{int(cost_steel):,}", f"{int(cost_lab):,}"]
        })
    with col_t2:
        st.metric(f"{view_mode}
