import streamlit as st
import math

# 1. Page Configuration
st.set_page_config(page_title="Arunachal Tank Design & BOQ Pro", page_icon="🏗️", layout="wide")

# Custom CSS for high-quality engineering UI
st.markdown("""
    <style>
    .main { background-color: #f8fafc; }
    div[data-testid="stMetricValue"] { font-size: 1.6rem; font-weight: 800; color: #1e3a8a; }
    .stNumberInput { margin-bottom: 2px; }
    .dim-text { font-size: 0.8rem; color: #475569; font-weight: bold; background: #f1f5f9; padding: 5px; border-radius: 4px; border: 1px solid #cbd5e1; display: inline-block; width: 100%; text-align: center; }
    .roof-warning { color: #b91c1c; font-weight: bold; background-color: #fee2e2; padding: 10px; border-radius: 8px; border: 1px solid #f87171; margin-bottom: 15px; }
    .m25-label { color: #059669; font-weight: bold; font-size: 0.9rem; margin-bottom: 10px; display: block; }
    </style>
    """, unsafe_allow_html=True)

st.title("🏙️ 4-Tank System: Design, BOQ & Costing")
st.caption("Integrated Engineering Tool | NBC 2016 & IS 3370 | M25 Concrete Mix")

# --- 2. SIDEBAR: BUILDING & MATERIAL SPECS ---
with st.sidebar:
    st.header("🏢 1. Building Specs")
    b_type = st.selectbox("Building Type", ["Residential (Apartments)", "Office/Commercial", "Hotel", "Educational"])
    occupants = st.number_input("Total Design Population", min_value=1, value=60)
    height = st.number_input("Building Height (m)", min_value=0.0, value=16.0)
    floor_area = st.number_input("Typical Floor Area (sqm)", min_value=0.0, value=400.0)
    
    st.header("🌧️ 2. Rainwater (Extra Benefit)")
    catchment = st.number_input("Rooftop Catchment Area (sqm)", min_value=0.0, value=250.0)
    rainfall = st.slider("Annual Rainfall (mm)", 1000, 4000, 2500)

    st.header("⚙️ 3. Material & Steel Selection")
    st.markdown("<span class='m25-label'>Concrete Grade: M25 (1:1:2)</span>", unsafe_allow_html=True)
    
    # MANUAL SELECTIONS FOR BOQ
    agg_size = st.selectbox("Select Aggregate Size", ["20 mm", "12 mm", "10 mm", "Mixed 20mm/10mm"])
    
    # Granular Steel Size Selection
    main_bar_dia = st.selectbox("Main Steel Size (Vertical/Base)", ["10 mm", "12 mm", "16 mm", "20 mm"], index=1)
    dist_bar_dia = st.selectbox("Distribution Steel Size", ["8 mm", "10 mm", "12 mm"], index=1)
    
    wp_agent = st.selectbox("Waterproofing Agent", ["Dr. Fixit LW+", "Fosroc Conplast", "Sika Plastocrete"])

    st.header("💰 4. Market Rates (₹)")
    rate_cement = st.number_input("Cement (Bag)", value=550)
    rate_sand = st.number_input("Sand (m³)", value=1800)
    rate_agg = st.number_input("Aggregate (m³)", value=2200)
    rate_steel = st.number_input("Steel (kg)", value=78)
    rate_wp = st.number_input("Waterproofing (Liter)", value=185)
    rate_labor = st.number_input("Labor (m³)", value=4500)

# --- 3. CORE CALCULATIONS ---

# Capacity Requirement Logic (RWH not included in core needs)
lpcd = {"Residential (Apartments)": 135, "Office/Commercial": 45, "Hotel": 180, "Educational": 45}[b_type]
total_dom_req = occupants * lpcd * 2 

def get_fire_min(h, area):
    if h <= 15: return (50000, 5000) if area > 250 else (0, 5000)
    elif 15 < h <= 30: return (75000, 10000)
    return (100000, 20000)

min_ug_fire, min_oh_fire = get_fire_min(height, floor_area)
total_fire_req = min_ug_fire + min_oh_fire

# Allocation Section
st.subheader("⚙️ Capacity Allocation")
c_in1, c_in2 = st.columns(2)
with c_in1:
    oh_dom = st.number_input(f"Domestic Overhead (Max {total_dom_req}L)", min_value=1000, max_value=int(total_dom_req), value=int(total_dom_req*0.4), step=500)
    ug_dom = total_dom_req - oh_dom
with c_in2:
    oh_fire = st.number_input(f"Fire Overhead (Min {min_oh_fire}L)", min_value=int(min_oh_fire), max_value=int(total_fire_req), value=int(min_oh_fire), step=500)
    ug_fire = total_fire_req - oh_fire

# Final Volumes
ug_total = ug_dom + ug_fire
rwh_bonus = max(((catchment * (rainfall/1000) * 0.8 * 1000) * 0.05), (catchment * 20))
total_roof_mt = (oh_dom + oh_fire) / 1000

# Dimensions & BOQ Function (Based on M25 Mix)
def get_dims(liters, d):
    if liters <= 0: return "N/A"
    side = math.sqrt((liters/1000) / d)
    return f"{side:.2f}m x {side:.2f}m x {d}m"

def calculate_boq(liters, depth, wall=0.2):
    if liters <= 0: return 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
    v = liters / 1000
    s = math.sqrt(v / depth)
    conc = ((2 * s * s) + (4 * s * depth)) * wall
    # Material Constants for M25 (1:1:2)
    cem = conc * 8.5
    snd = conc * 0.45
    agg = conc * 0.90
    stl = conc * 105
    wp = cem * 0.2 # 200ml per bag of cement
    return conc, cem, snd, agg, stl, wp

# Calculate all data points for display
q_ug = calculate_boq(ug_total, 2.5, 0.20)
q_ohd = calculate_boq(oh_dom, 1.5, 0.15)
q_ohf = calculate_boq(oh_fire, 1.5, 0.15)

# --- 4. UI: TABS ---
tab1, tab2 = st.tabs(["📊 Capacity, Weight & Size", "💰 Detailed BOQ & Costing"])

with tab1:
    if total_roof_mt > 15:
        st.markdown(f"<div class='roof-warning'>⚠️ HIGH ROOF LOAD: {total_roof_mt:.2f} MT. Columns require Seismic Detailing.</div>", unsafe_allow_html=True)
    
    st.subheader("Tank Capacity Distribution")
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
        st.markdown(f"<div class='dim-text'>Portable PVC Tank</div>", unsafe_allow_html=True)

    st.divider()
    f_dep = (ug_fire / ug_total) * 2.5 if ug_total > 0 else 0
    st.info(f"⚓ **Suction Tip:** Set Domestic Intake at **{f_dep + 0.2:.2f}m** from the base in the UG tank to preserve fire storage.")

with tab2:
    st.subheader("M25 Detailed Bill of Quantities")
    view = st.selectbox("View BOQ For:", ["Total Project", "Domestic OH Tank Only", "Fire Fighting OH Tank Only", "Main UG Combined Tank Only"])
    
    if view == "Total Project":
        conc, cem, snd, agg, stl, wp = (q_ug[0]+q_ohd[0]+q_ohf[0]), (q_ug[1]+q_ohd[1]+q_ohf[1]), (q_ug[2]+q_ohd[2]+q_ohf[2]), (q_ug[3]+q_ohd[3]+q_ohf[3]), (q_ug[4]+q_ohd[4]+q_ohf[4]), (q_ug[5]+q_ohd[5]+q_ohf[5])
    elif view == "Domestic OH Tank Only":
        conc, cem, snd, agg, stl, wp = q_ohd
    elif view == "Fire Fighting OH Tank Only":
        conc, cem, snd, agg, stl, wp = q_ohf
    else:
        conc, cem, snd, agg, stl, wp = q_ug

    # Cost Breakdown
    cost_cem, cost_snd, cost_agg, cost_stl, cost_wp, cost_lab = cem*rate_cement, snd*rate_sand, agg*rate_agg, stl*rate_steel, wp*rate_wp, conc*rate_labor
    total_sec = cost_cem + cost_snd + cost_agg + cost_stl + cost_wp + cost_lab

    tcol1, tcol2 = st.columns([2, 1])
    with tcol1:
        st.write(f"### Materials: {view}")
        st.table({
            "Material": [
                "Cement (Bags)", 
                f"Aggregate ({agg_size})", 
                "Sand (m³)", 
                f"Steel: {main_bar_dia} (Main)", 
                f"Steel: {dist_bar_dia} (Dist)", 
                f"Waterproofing ({wp_agent})", 
                "Labor & Shuttering"
            ],
            "Quantity": [
                f"{math.ceil(cem)}", 
                f"{agg:.2f} m³", 
                f"{snd:.2f} m³", 
                f"{math.ceil(stl*0.6)} kg", 
                f"{math.ceil(stl*0.4)} kg", 
                f"{wp:.2f} L", 
                f"{conc:.2f} m³"
            ],
            "Estimate (₹)": [
                f"{int(cost_cem):,}", 
                f"{int(cost_agg):,}", 
                f"{int(cost_snd):,}", 
                f"{int(cost_stl*0.6):,}", 
                f"{int(cost_stl*0.4):,}", 
                f"{int(cost_wp):,}", 
                f"{int(cost_lab):,}"
            ]
        })
    with tcol2:
        st.metric(f"Estimate ({view})", f"₹ {int(total_sec):,}")
        if view != "Total Project":
            # Calculate full project cost for comparison
            g_cost = (q_ug[1]+q_ohd[1]+q_ohf[1])*rate_cement + (q_ug[2]+q_ohd[2]+q_ohf[2])*rate_sand + (q_ug[3]+q_ohd[3]+q_ohf[3])*rate_agg + (q_ug[4]+q_ohd[4]+q_ohf[4])*rate_steel + (q_ug[5]+q_ohd[5]+q_ohf[5])*rate_wp + (q_ug[0]+q_ohd[0]+q_ohf[0])*rate_labor
            st.metric("Project Grand Total", f"₹ {int(g_cost):,}")
        
        st.success("**M25 Mix (1:1:2)**: Quantities include 8.5 bags of cement per cubic meter to ensure water-tightness.")

st.divider()
st.download_button("💾 Export Detailed BOQ & Design", f"Project Summary\nTotal Cost: ₹{int(total_sec)}", "Detailed_Design_Report.txt")
