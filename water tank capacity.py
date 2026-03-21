import streamlit as st
import math

# 1. Configuration
st.set_page_config(page_title="Arunachal Tank Design & BOQ Pro", page_icon="🏗️", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #f8fafc; }
    div[data-testid="stMetricValue"] { font-size: 1.5rem; font-weight: 800; color: #1e3a8a; }
    .stNumberInput { margin-bottom: 2px; }
    .dim-text { font-size: 0.8rem; color: #475569; font-weight: bold; background: #f1f5f9; padding: 5px; border-radius: 4px; border: 1px solid #cbd5e1; display: inline-block; width: 100%; text-align: center; }
    .roof-warning { color: #b91c1c; font-weight: bold; background-color: #fee2e2; padding: 10px; border-radius: 8px; border: 1px solid #f87171; }
    </style>
    """, unsafe_allow_html=True)

st.title("🏙️ 4-Tank Engineering & BOQ Dashboard")
st.caption("Requirement: Domestic & Fire | Bonus: Rainwater Harvesting (Arunachal Pradesh)")

# --- 2. SIDEBAR INPUTS ---
with st.sidebar:
    st.header("🏢 Building Specs")
    b_type = st.selectbox("Building Type", ["Residential (Apartments)", "Office/Commercial", "Hotel", "Educational"])
    occupants = st.number_input("Total Population", min_value=1, value=60)
    height = st.number_input("Building Height (m)", min_value=0.0, value=16.0)
    floor_area = st.number_input("Typical Floor Area (sqm)", min_value=0.0, value=400.0)
    
    st.header("🌧️ Rainwater (Bonus)")
    catchment = st.number_input("Rooftop Area (sqm)", min_value=0.0, value=250.0)
    rainfall = st.slider("Annual Rainfall (mm)", 1000, 4000, 2500)

    st.header("💰 Market Rates (₹)")
    rate_cement = st.number_input("Cement (Bag)", value=550)
    rate_sand = st.number_input("Sand (m³)", value=1800)
    rate_agg = st.number_input("Aggregate (m³)", value=2200)
    rate_steel = st.number_input("Steel (kg)", value=78)
    rate_labor = st.number_input("Labor (m³)", value=4500)

# --- 3. ALL CALCULATIONS (Done upfront for stability) ---

# Core Capacities
lpcd = {"Residential (Apartments)": 135, "Office/Commercial": 45, "Hotel": 180, "Educational": 45}[b_type]
total_dom = occupants * lpcd * 2 

def get_fire(h, area):
    if h <= 15: return (50000, 5000) if area > 250 else (0, 5000)
    elif 15 < h <= 30: return (75000, 10000)
    return (100000, 20000)

min_ug_fire, min_oh_fire = get_fire(height, floor_area)
total_fire = min_ug_fire + min_oh_fire

# Input Allocation
st.subheader("⚙️ Capacity Allocation")
col_in1, col_in2 = st.columns(2)
with col_in1:
    oh_dom = st.number_input(f"Domestic Overhead (Max {total_dom}L)", min_value=1000, max_value=int(total_dom), value=int(total_dom*0.4), step=500)
    ug_dom = total_dom - oh_dom
with col_in2:
    oh_fire = st.number_input(f"Fire Overhead (Min {min_oh_fire}L)", min_value=int(min_oh_fire), max_value=int(total_fire), value=int(min_oh_fire), step=500)
    ug_fire = total_fire - oh_fire

ug_total = ug_dom + ug_fire
rwh_bonus = max(((catchment * (rainfall/1000) * 0.8 * 1000) * 0.05), (catchment * 20))
total_roof_mt = (oh_dom + oh_fire) / 1000

# Dimensions & BOQ Function
def get_dims(liters, d):
    if liters <= 0: return "N/A"
    side = math.sqrt((liters/1000) / d)
    return f"{side:.2f}m x {side:.2f}m x {d}m"

def calc_materials(liters, depth, wall=0.2):
    if liters <= 0: return 0.0, 0.0, 0.0, 0.0, 0.0
    v = liters / 1000
    s = math.sqrt(v / depth)
    conc = ((2 * s * s) + (4 * s * depth)) * wall
    return conc, conc*8.5, conc*0.45, conc*0.9, conc*105

# Process all material data
q_ug = calc_materials(ug_total, 2.5, 0.20)
q_ohd = calc_materials(oh_dom, 1.5, 0.15)
q_ohf = calc_materials(oh_fire, 1.5, 0.15)

# --- 4. UI: TABS ---
tab1, tab2 = st.tabs(["📊 Capacity, Weight & Size", "💰 BOQ & Cost Estimation"])

with tab1:
    if total_roof_mt > 15:
        st.markdown(f"<div class='roof-warning'>⚠️ HIGH ROOF LOAD: {total_roof_mt:.2f} MT. Columns require Seismic Detailing.</div>", unsafe_allow_html=True)
    
    st.subheader("Project Capacity Distribution")
    # Forced 4-column layout
    m1, m2, m3, m4 = st.columns(4)
    
    with m1:
        st.metric("OH Domestic", f"{math.ceil(oh_dom)} L", f"{oh_dom/1000:.1f} MT")
        st.markdown(f"<div class='dim-text'>{get_dims(oh_dom, 1.5)}</div>", unsafe_allow_html=True)
    with m2:
        st.metric("OH Fire", f"{math.ceil(oh_fire)} L", f"{oh_fire/1000:.1f} MT")
        st.markdown(f"<div class='dim-text'>{get_dims(oh_fire, 1.5)}</div>", unsafe_allow_html=True)
    with m3:
        st.metric("UG Combined", f"{math.ceil(ug_total)} L", f"{ug_total/1000:.1f} MT")
        st.markdown(f"<div class='dim-text'>{get_dims(ug_total, 2.5)}</div>", unsafe_allow_html=True)
    with m4:
        st.metric("Bonus: RWH", f"{math.ceil(rwh_bonus)} L", f"{rwh_bonus/1000:.1f} MT")
        st.markdown(f"<div class='dim-text'>Portable Tank Size</div>", unsafe_allow_html=True)

    st.divider()
    f_dep = (ug_fire / ug_total) * 2.5 if ug_total > 0 else 0
    st.info(f"⚓ **Suction Tip:** Set Domestic Intake at **{f_dep + 0.2:.2f}m** from the base in the UG tank to lock the fire reserve.")

with tab2:
    st.subheader("BOQ Material Breakdown")
    # Dropdown to select calculation view
    view = st.selectbox("View BOQ For:", ["Total Project", "Domestic OH Tank Only", "Fire Fighting OH Tank Only", "Main UG Combined Tank Only"])
    
    if view == "Total Project":
        c, cem, snd, agg, stl = (q_ug[0]+q_ohd[0]+q_ohf[0]), (q_ug[1]+q_ohd[1]+q_ohf[1]), (q_ug[2]+q_ohd[2]+q_ohf[2]), (q_ug[3]+q_ohd[3]+q_ohf[3]), (q_ug[4]+q_ohd[4]+q_ohf[4])
    elif view == "Domestic OH Tank Only":
        c, cem, snd, agg, stl = q_ohd
    elif view_mode == "Fire Fighting OH Tank Only": # Fixed logic
        c, cem, snd, agg, stl = q_ohf
    else:
        c, cem, snd, agg, stl = q_ug

    # Cost Calcs
    cost_data = {
        "Material": ["Cement (Bags)", "Sand (m³)", "Aggregate (m³)", "Steel (kg)", "Labor/Shuttering"],
        "Quantity": [f"{math.ceil(cem)}", f"{snd:.2f}", f"{agg:.2f}", f"{math.ceil(stl)}", f"{c:.2f} m³"],
        "Cost (₹)": [f"{int(cem*rate_cement):,}", f"{int(snd*rate_sand):,}", f"{int(agg*rate_agg):,}", f"{int(stl*rate_steel):,}", f"{int(c*rate_labor):,}"]
    }
    
    col_t1, col_t2 = st.columns([2, 1])
    with col_t1:
        st.write(f"### Materials: {view}")
        st.table(cost_data)
    with col_t2:
        sel_total = (cem*rate_cement) + (snd*rate_sand) + (agg*rate_agg) + (stl*rate_steel) + (c*rate_labor)
        st.metric(f"{view} Cost", f"₹ {int(sel_total):,}")
        if view != "Total Project":
            grand = (q_ug[1]+q_ohd[1]+q_ohf[1])*rate_cement + (q_ug[2]+q_ohd[2]+q_ohf[2])*rate_sand + (q_ug[3]+q_ohd[3]+q_ohf[3])*rate_agg + (q_ug[4]+q_ohd[4]+q_ohf[4])*rate_steel + (q_ug[0]+q_ohd[0]+q_ohf[0])*rate_labor
            st.metric("Grand Total (All Tanks)", f"₹ {int(grand):,}")

st.divider()
st.download_button("💾 Download Full Tech Report", f"Total Project Cost: ₹{int((q_ug[1]+q_ohd[1]+q_ohf[1])*rate_cement + (q_ug[2]+q_ohd[2]+q_ohf[2])*rate_sand + (q_ug[3]+q_ohd[3]+q_ohf[3])*rate_agg + (q_ug[4]+q_ohd[4]+q_ohf[4])*rate_steel + (q_ug[0]+q_ohd[0]+q_ohf[0])*rate_labor)}", "Tank_Design_Report.txt")
