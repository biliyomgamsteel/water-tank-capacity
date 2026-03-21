import streamlit as st
import math

# 1. Configuration
st.set_page_config(page_title="Arunachal Tank Design & BOQ Pro", page_icon="🏗️", layout="wide")

# Custom CSS for UI styling
st.markdown("""
    <style>
    .main { background-color: #f8fafc; }
    div[data-testid="stMetricValue"] { font-size: 1.5rem; font-weight: 800; color: #1e3a8a; }
    .stNumberInput { margin-bottom: 2px; }
    .dim-text { font-size: 0.8rem; color: #475569; font-weight: bold; background: #f1f5f9; padding: 5px; border-radius: 4px; border: 1px solid #cbd5e1; display: inline-block; width: 100%; text-align: center; }
    .roof-warning { color: #b91c1c; font-weight: bold; background-color: #fee2e2; padding: 10px; border-radius: 8px; border: 1px solid #f87171; }
    .m25-tag { color: #059669; font-weight: bold; font-size: 0.9rem; }
    </style>
    """, unsafe_allow_html=True)

st.title("🏙️ 4-Tank System: Design, BOQ & Costing")
st.caption("Integrated Engineering Tool | NBC 2016 & IS 3370 (M25 Grade Mix)")

# --- 2. SIDEBAR INPUTS ---
with st.sidebar:
    st.header("🏢 1. Building Specs")
    b_type = st.selectbox("Building Type", ["Residential (Apartments)", "Office/Commercial", "Hotel", "Educational"])
    occupants = st.number_input("Total Design Population", min_value=1, value=60)
    height = st.number_input("Building Height (m)", min_value=0.0, value=16.0)
    floor_area = st.number_input("Typical Floor Area (sqm)", min_value=0.0, value=400.0)
    
    st.header("⚙️ 2. Material & Mix Specs")
    st.markdown("<span class='m25-tag'>Mix Design: M25 (1:1:2)</span>", unsafe_allow_html=True)
    agg_size = st.selectbox("Preferred Aggregate Size", ["20 mm", "10 mm", "Mixed 20/10 mm"])
    main_bar = st.selectbox("Main Steel Dia (Vertical/Base)", ["12 mm", "16 mm", "20 mm"])
    dist_bar = st.selectbox("Distribution Steel Dia", ["8 mm", "10 mm"])
    wp_brand = st.selectbox("Waterproofing Brand", ["Dr. Fixit LW+", "Fosroc Conplast", "Sika Plastocrete"])
    
    st.header("💰 3. Market Rates (₹)")
    rate_cement = st.number_input("Cement (per Bag)", value=550)
    rate_sand = st.number_input("Sand (per m³)", value=1800)
    rate_agg = st.number_input("Aggregate (per m³)", value=2200)
    rate_steel = st.number_input("Steel (per kg)", value=78)
    rate_wp = st.number_input("Waterproofing (per Liter)", value=180)
    rate_labor = st.number_input("Labor & Shuttering (per m³)", value=4500)

# --- 3. CALCULATIONS ---
# Capacity Logic
lpcd = {"Residential (Apartments)": 135, "Office/Commercial": 45, "Hotel": 180, "Educational": 45}[b_type]
total_dom_req = occupants * lpcd * 2 

def get_fire_min(h, area):
    if h <= 15: return (50000, 5000) if area > 250 else (0, 5000)
    elif 15 < h <= 30: return (75000, 10000)
    return (100000, 20000)

min_ug_fire, min_oh_fire = get_fire_min(height, floor_area)
total_fire_req = min_ug_fire + min_oh_fire

# Allocation Section
st.subheader("⚙️ Manual Tank Capacity Allocation")
c_in1, c_in2 = st.columns(2)
with c_in1:
    oh_dom_liters = st.number_input(f"Domestic Overhead (Max: {total_dom_req}L)", min_value=1000, max_value=int(total_dom_req), value=int(total_dom_req*0.4), step=500)
    ug_dom_liters = total_dom_req - oh_dom_liters
with c_in2:
    oh_fire_liters = st.number_input(f"Fire Fighting Overhead (Min: {min_oh_fire}L)", min_value=int(min_oh_fire), max_value=int(total_fire_req), value=int(min_oh_fire), step=500)
    ug_fire_liters = total_fire_req - oh_fire_liters

ug_combined_liters = ug_dom_liters + ug_fire_liters
# Bonus RWH (Stored separately)
catchment = st.sidebar.number_input("Rooftop Catchment Area (sqm)", value=250.0)
rainfall = st.sidebar.slider("Annual Rainfall (mm)", 1000, 4000, 2500)
rwh_bonus = max(((catchment * (rainfall/1000) * 0.8 * 1000) * 0.05), (catchment * 20))

total_roof_mt = (oh_dom_liters + oh_fire_liters) / 1000

# Dimensions & BOQ Function
def get_dims_str(liters, d):
    if liters <= 0: return "N/A"
    side = math.sqrt((liters/1000) / d)
    return f"{side:.2f}m x {side:.2f}m x {d}m"

def calc_materials(liters, depth, wall=0.2):
    if liters <= 0: return 0.0, 0.0, 0.0, 0.0, 0.0
    v = liters / 1000
    s = math.sqrt(v / depth)
    conc = ((2 * s * s) + (4 * s * depth)) * wall
    # M25 Thumb Rules
    cem = conc * 8.5
    snd = conc * 0.45
    agg = conc * 0.90
    stl = conc * 105 # kg/m3
    wp = cem * 0.2 # 200ml per bag
    return conc, cem, snd, agg, stl, wp

# Process BOQ for each tank
ug_q = calc_materials(ug_combined_liters, 2.5, 0.20)
ohd_q = calc_materials(oh_dom_liters, 1.5, 0.15)
ohf_q = calc_materials(oh_fire_liters, 1.5, 0.15)

# --- 4. UI: MAIN TABS ---
tab1, tab2 = st.tabs(["📊 Capacity, Weight & Size", "💰 Detailed BOQ & Cost Estimation"])

with tab1:
    if total_roof_mt > 15:
        st.markdown(f"<div class='roof-warning'>⚠️ HIGH ROOF LOAD: {total_roof_mt:.2f} MT. Columns require M30 Concrete.</div>", unsafe_allow_html=True)
    
    cA, cB, cC, cD = st.columns(4)
    with cA:
        st.metric("OH Domestic", f"{math.ceil(oh_dom_liters)} L", f"{oh_dom_liters/1000:.1f} MT")
        st.markdown(f"<div class='dim-text'>{get_dims_str(oh_dom_liters, 1.5)}</div>", unsafe_allow_html=True)
    with cB:
        st.metric("OH Fire", f"{math.ceil(oh_fire_liters)} L", f"{oh_fire_liters/1000:.1f} MT")
        st.markdown(f"<div class='dim-text'>{get_dims_str(oh_fire_liters, 1.5)}</div>", unsafe_allow_html=True)
    with cC:
        st.metric("UG Combined", f"{math.ceil(ug_combined_liters)} L", f"{ug_combined_liters/1000:.1f} MT")
        st.markdown(f"<div class='dim-text'>{get_dims_str(ug_combined_liters, 2.5)}</div>", unsafe_allow_html=True)
    with cD:
        st.metric("Bonus: RWH", f"{math.ceil(rwh_bonus)} L", f"{rwh_bonus/1000:.1f} MT")
        st.markdown("<div class='dim-text'>Portable PVC Tank</div>", unsafe_allow_html=True)
    
    st.divider()
    f_dep = (ug_fire_liters / ug_combined_liters) * 2.5 if ug_combined_liters > 0 else 0
    st.info(f"⚓ **Suction Tip:** Place Domestic Intake at **{f_dep + 0.2:.2f}m** from the base in the UG tank.")

with tab2:
    view = st.selectbox("View BOQ For:", ["Total Project", "Domestic OH Tank Only", "Fire Fighting OH Tank Only", "Main UG Combined Tank Only"])
    
    if view == "Total Project":
        conc, cem, snd, agg, stl, wp = (ug_q[0]+ohd_q[0]+ohf_q[0]), (ug_q[1]+ohd_q[1]+ohf_q[1]), (ug_q[2]+ohd_q[2]+ohf_q[2]), (ug_q[3]+ohd_q[3]+ohf_q[3]), (ug_q[4]+ohd_q[4]+ohf_q[4]), (ug_q[5]+ohd_q[5]+ohf_q[5])
    elif view == "Domestic OH Tank Only":
        conc, cem, snd, agg, stl, wp = ohd_q
    elif view == "Fire Fighting OH Tank Only":
        conc, cem, snd, agg, stl, wp = ohf_q
    else:
        conc, cem, snd, agg, stl, wp = ug_q

    # Breakdown Table
    cost_data = [
        {"Item": "Cement (Bags)", "Specification": "OPC 43/53 Grade", "Qty": f"{math.ceil(cem)}", "Cost": f"₹ {int(cem*rate_cement):,}"},
        {"Item": f"Aggregate ({agg_size})", "Specification": "Crushed Stone", "Qty": f"{agg:.2f} m³", "Cost": f"₹ {int(agg*rate_agg):,}"},
        {"Item": "Sand", "Specification": "River Sand (Screened)", "Qty": f"{snd:.2f} m³", "Cost": f"₹ {int(snd*rate_sand):,}"},
        {"Item": f"Steel ({main_bar})", "Specification": "Main Reinforcement (60%)", "Qty": f"{math.ceil(stl*0.6)} kg", "Cost": f"₹ {int(stl*0.6*rate_steel):,}"},
        {"Item": f"Steel ({dist_bar})", "Specification": "Distribution (40%)", "Qty": f"{math.ceil(stl*0.4)} kg", "Cost": f"₹ {int(stl*0.4*rate_steel):,}"},
        {"Item": f"Waterproofing ({wp_brand})", "Specification": "Liquid Admixture", "Qty": f"{wp:.2f} L", "Cost": f"₹ {int(wp*rate_wp):,}"},
        {"Item": "Labor/Shuttering", "Specification": "M25 RCC Work", "Qty": f"{conc:.2f} m³", "Cost": f"₹ {int(conc*rate_labor):,}"}
    ]
    
    col_t1, col_t2 = st.columns([2, 1])
    with col_t1:
        st.write(f"### 🧱 Material Breakdown: {view}")
        st.table(cost_data)
    with col_t2:
        sel_total = (cem*rate_cement) + (agg*rate_agg) + (snd*rate_sand) + (stl*rate_steel) + (wp*rate_wp) + (conc*rate_labor)
        st.metric(f"{view} Estimation", f"₹ {int(sel_total):,}")
        st.success(f"**Mix Detail:** M25 Concrete @ 1:1:2 Ratio. Recommended Water-Cement ratio: 0.45")

st.divider()
st.download_button("💾 Download Full Tech & BOQ Report", f"Total Project Cost: ₹{int(sel_total)}", "Water_Tank_Pro_Report.txt")
