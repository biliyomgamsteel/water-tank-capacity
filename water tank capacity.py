import streamlit as st
import math

# 1. Page Configuration
st.set_page_config(page_title="Arunachal Tank Design & BOQ Pro", page_icon="🏗️", layout="wide")

# Professional UI Styling
st.markdown("""
    <style>
    .main { background-color: #f8fafc; }
    div[data-testid="stMetricValue"] { font-size: 1.5rem; font-weight: 800; color: #1e3a8a; }
    .dim-box { font-size: 0.85rem; color: #1e293b; background: #f1f5f9; padding: 10px; border-radius: 6px; border: 1px solid #cbd5e1; text-align: center; font-family: monospace; margin-top: 5px; }
    .roof-warning { color: #b91c1c; font-weight: bold; background-color: #fee2e2; padding: 12px; border-radius: 8px; border: 1px solid #f87171; margin-bottom: 20px; }
    .m25-tag { color: #047857; font-weight: bold; font-size: 0.9rem; }
    </style>
    """, unsafe_allow_html=True)

st.title("🏙️ 4-Tank System: Design & Detailed BOQ")
st.caption("Requirement: Domestic & Fire | Bonus: Rainwater Harvesting | M25 Grade")

# --- 2. SIDEBAR: FULL MANUAL SELECTIONS ---
with st.sidebar:
    st.header("🏢 1. Building Specs")
    b_type = st.selectbox("Building Type", ["Residential (Apartments)", "Office/Commercial", "Hotel", "Educational"])
    occupants = st.number_input("Total Design Population", min_value=1, value=60)
    height = st.number_input("Building Height (m)", min_value=0.0, value=16.0)
    floor_area = st.number_input("Typical Floor Area (sqm)", min_value=0.0, value=400.0)
    
    st.header("🌧️ 2. Rainwater Potential")
    catchment = st.number_input("Rooftop Catchment (sqm)", min_value=0.0, value=250.0)
    rainfall = st.slider("Annual Rainfall (mm)", 1000, 4000, 2500)

    st.header("🏗️ 3. Material Selection (M25)")
    # MANUAL SELECTION FOR AGGREGATE SIZE
    user_agg_size = st.selectbox("Select Aggregate Size", ["20 mm", "12 mm", "10 mm", "Mixed (20/10 mm)"])
    
    # MANUAL SELECTION FOR STEEL DIAMETERS
    user_main_steel = st.selectbox("Main Steel Dia (Base/Walls)", ["10 mm", "12 mm", "16 mm", "20 mm"], index=1)
    user_dist_steel = st.selectbox("Distribution Steel Dia", ["8 mm", "10 mm", "12 mm"], index=1)
    
    # WATERPROOFING TAG
    user_wp_agent = st.selectbox("Waterproofing Admixture", ["Dr. Fixit LW+", "Fosroc Conplast", "Sika Plastocrete"])

    st.header("💰 4. Market Rates (₹)")
    rate_cement = st.number_input("Cement (per Bag)", value=550)
    rate_sand = st.number_input("Sand (per m³)", value=1800)
    rate_agg = st.number_input("Aggregate (per m³)", value=2200)
    rate_steel = st.number_input("Steel (per kg)", value=78)
    rate_wp = st.number_input("Waterproofing (per L)", value=185)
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

# Allocation Inputs
st.subheader("⚙️ Capacity Allocation")
c_in1, c_in2 = st.columns(2)
with c_in1:
    oh_dom = st.number_input(f"Domestic Overhead (Max {total_dom_req}L)", min_value=1000, max_value=int(total_dom_req), value=int(total_dom_req*0.4), step=500)
    ug_dom = total_dom_req - oh_dom
with c_in2:
    oh_fire = st.number_input(f"Fire Overhead (Min {min_oh_fire}L)", min_value=int(min_oh_fire), max_value=int(total_fire_req), value=int(min_oh_fire), step=500)
    ug_fire = total_fire_req - oh_fire

# Volumes (RWH as separate bonus)
ug_total = ug_dom + ug_fire
rwh_bonus = max(((catchment * (rainfall/1000) * 0.8 * 1000) * 0.05), (catchment * 20))
total_roof_mt = (oh_dom + oh_fire) / 1000

# Dimensions & BOQ Function (M25 Standard)
def get_dims_str(liters, d):
    if liters <= 0: return "N/A"
    side = math.sqrt((liters/1000) / d)
    return f"{side:.2f}m x {side:.2f}m x {d}m"

def calculate_boq(liters, depth, wall=0.2):
    if liters <= 0: return 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
    v = liters / 1000
    s = math.sqrt(v / depth)
    conc_vol = ((2 * s * s) + (4 * s * depth)) * wall
    # M25 Constants: 1:1:2 mix
    cem = conc_vol * 8.5 
    snd = conc_vol * 0.45
    agg = conc_vol * 0.90
    stl = conc_vol * 105
    wp = cem * 0.2 # 200ml per bag
    return conc_vol, cem, snd, agg, stl, wp

# Upfront Calculations
q_ug = calculate_boq(ug_total, 2.5, 0.20)
q_ohd = calculate_boq(oh_dom, 1.5, 0.15)
q_ohf = calculate_boq(oh_fire, 1.5, 0.15)

# --- 4. UI TABS ---
tab1, tab2 = st.tabs(["📊 Capacity, Weight & Size", "💰 Detailed BOQ & Costing"])

with tab1:
    if total_roof_mt > 15:
        st.markdown(f"<div class='roof-warning'>⚠️ ROOF LOAD ALERT: {total_roof_mt:.2f} MT. Columns require Seismic Detailing.</div>", unsafe_allow_html=True)
    
    # 4-Column Forced Row for 4 Tanks
    colA, colB, colC, colD = st.columns(4)
    with colA:
        st.metric("OH Domestic", f"{math.ceil(oh_dom)} L", f"{oh_dom/1000:.1f} MT")
        st.markdown(f"<div class='dim-box'>{get_dims_str(oh_dom, 1.5)}</div>", unsafe_allow_html=True)
    with colB:
        st.metric("OH Fire", f"{math.ceil(oh_fire)} L", f"{oh_fire/1000:.1f} MT")
        st.markdown(f"<div class='dim-box'>{get_dims_str(oh_fire, 1.5)}</div>", unsafe_allow_html=True)
    with colC:
        st.metric("UG Combined", f"{math.ceil(ug_total)} L", f"{ug_total/1000:.1f} MT")
        st.markdown(f"<div class='dim-box'>{get_dims_str(ug_total, 2.5)}</div>", unsafe_allow_html=True)
    with colD:
        st.metric("Bonus: RWH", f"{math.ceil(rwh_bonus)} L", f"{rwh_bonus/1000:.1f} MT")
        st.markdown(f"<div class='dim-box'>Portable PVC/Poly</div>", unsafe_allow_html=True)

    st.divider()
    f_dep = (ug_fire / ug_total) * 2.5 if ug_total > 0 else 0
    st.info(f"⚓ **Suction Tip:** Place Domestic Intake at **{f_dep + 0.2:.2f}m** from the base in the UG tank.")

with tab2:
    st.subheader("M25 Grade Bill of Quantities")
    view = st.selectbox("Show BOQ for:", ["Total Project", "Domestic OH Tank Only", "Fire Fighting OH Tank Only", "Main UG Combined Tank Only"])
    
    if view == "Total Project":
        conc, cem, snd, agg, stl, wp = (q_ug[0]+q_ohd[0]+q_ohf[0]), (q_ug[1]+q_ohd[1]+q_ohf[1]), (q_ug[2]+q_ohd[2]+q_ohf[2]), (q_ug[3]+q_ohd[3]+q_ohf[3]), (q_ug[4]+q_ohd[4]+q_ohf[4]), (q_ug[5]+q_ohd[5]+q_ohf[5])
    elif view == "Domestic OH Tank Only":
        conc, cem, snd, agg, stl, wp = q_ohd
    elif view == "Fire Fighting OH Tank Only":
        conc, cem, snd, agg, stl, wp = q_ohf
    else:
        conc, cem, snd, agg, stl, wp = q_ug

    # The Detailed Material Table
    boq_table = [
        {"Material": "Cement (Bags)", "Specification": "M25 (1:1:2 Mix)", "Quantity": f"{math.ceil(cem)}", "Cost (₹)": f"{int(cem*rate_cement):,}"},
        {"Material": f"Aggregate ({user_agg_size})", "Specification": "Crushed Blue Stone", "Quantity": f"{agg:.2f} m³", "Cost (₹)": f"{int(agg*rate_agg):,}"},
        {"Material": "Sand", "Specification": "River Sand", "Quantity": f"{snd:.2f} m³", "Cost (₹)": f"{int(snd*rate_sand):,}"},
        {"Material": f"Steel ({user_main_steel})", "Specification": "Main Bars (60%)", "Quantity": f"{math.ceil(stl*0.6)} kg", "Cost (₹)": f"{int(stl*0.6*rate_steel):,}"},
        {"Material": f"Steel ({user_dist_steel})", "Specification": "Distribution (40%)", "Quantity": f"{math.ceil(stl*0.4)} kg", "Cost (₹)": f"{int(stl*0.4*rate_steel):,}"},
        {"Material": f"Waterproofing ({user_wp_agent})", "Specification": "Liquid Admixture", "Quantity": f"{wp:.2f} L", "Cost (₹)": f"{int(wp*rate_wp):,}"},
        {"Material": "Labor/Shuttering", "Specification": "RCC Masonry", "Quantity": f"{conc:.2f} m³", "Cost (₹)": f"{int(conc*rate_labor):,}"}
    ]
    
    st.table(boq_table)
    
    final_cost = (cem*rate_cement) + (agg*rate_agg) + (snd*rate_sand) + (stl*rate_steel) + (wp*rate_wp) + (conc*rate_labor)
    st.metric(f"Total Estimate ({view})", f"₹ {int(final_cost):,}")

st.divider()
st.download_button("💾 Export Full BOQ Report", f"Project Summary\nTotal Cost: ₹{int(final_cost)}", "Tank_BOQ_Report.txt")
