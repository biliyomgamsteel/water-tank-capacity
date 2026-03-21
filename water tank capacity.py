import streamlit as st
import math

# Page configuration
st.set_page_config(page_title="Arunachal Tank Design Pro", page_icon="🏗️", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #f4f7f6; }
    div[data-testid="stMetricValue"] { font-size: 1.8rem; font-weight: 800; color: #2E4053; }
    .stAlert { border-radius: 12px; border: 1px solid #d1d5db; }
    </style>
    """, unsafe_allow_html=True)

st.title("🛡️ Building Water & Fire Safety System")
st.caption("Customized for Arunachal Pradesh | Seismic Zone V | NBC 2016 Compliant")

# --- SIDEBAR: INPUTS ---
with st.sidebar:
    st.header("📍 Project Parameters")
    project = st.text_input("Project Name", "Commercial-Residential Mix")
    occupancy = st.selectbox("Occupancy Type", ["Residential", "Office", "Hotel", "Educational"])
    
    st.subheader("🏢 Building Metrics")
    occupants = st.number_input("Design Population (Total Users)", min_value=1, value=40)
    height = st.number_input("Total Height of Building (m)", min_value=0.0, value=15.5)
    floor_area = st.number_input("Typical Floor Area (sqm)", min_value=0.0, value=400.0)
    
    st.subheader("🌧️ Rainwater Harvesting")
    catchment = st.number_input("Rooftop Catchment Area (sqm)", min_value=0.0, value=250.0)
    roof_type = st.selectbox("Roofing Sheet/Material", ["CGI Sheet (Eff. 0.9)", "Concrete (Eff. 0.7)"])
    rainfall = st.slider("Annual Rainfall (mm)", 1000, 4000, 2500)

# --- ENGINE: CALCULATIONS ---

# 1. DOMESTIC TANK (Population Based)
lpcd = {"Residential": 135, "Office": 45, "Hotel": 180, "Educational": 45}[occupancy]
dom_liters = occupants * lpcd * 2  # 2-day reserve for Arunachal hills
dom_mt = dom_liters / 1000

# 2. FIRE TANK (Fixed Static Reserve per NBC)
def get_fire_specs(h, area):
    if h <= 15:
        # Low rise
        return (50000, 5000) if area > 250 else (0, 5000)
    elif 15 < h <= 30:
        # Mid rise
        return (75000, 10000)
    else:
        # High rise (>30m)
        return (100000, 20000)

ug_fire_liters, oh_fire_liters = get_fire_specs(height, floor_area)
total_fire_liters = ug_fire_liters + oh_fire_liters
fire_mt = total_fire_liters / 1000

# 3. RAINWATER HARVESTING (Mandatory Storage)
coeff = 0.9 if "CGI" in roof_type else 0.7
rwh_potential = catchment * (rainfall/1000) * coeff * 1000
rwh_liters = max((rwh_potential * 0.05), (catchment * 20))
rwh_mt = rwh_liters / 1000

# --- UI: DASHBOARD ---

st.subheader("📦 Final Tank Capacity Summary")
c1, c2, c3 = st.columns(3)

with c1:
    st.info("### 🏠 Domestic Tank")
    st.metric("Volume (L)", f"{math.ceil(dom_liters)} L")
    st.metric("Weight (MT)", f"{dom_mt:.2f} MT")
    st.caption("Based on Occupancy x 135 LPCD")

with c2:
    st.error("### 🔥 Fire Safety Tank")
    st.metric("Volume (L)", f"{math.ceil(total_fire_liters)} L")
    st.metric("Weight (MT)", f"{fire_mt:.2f} MT")
    st.caption("Static Reserve per NBC 2016")

with c3:
    st.success("### 🌧️ RWH Tank")
    st.metric("Volume (L)", f"{math.ceil(rwh_liters)} L")
    st.metric("Weight (MT)", f"{rwh_mt:.2f} MT")
    st.caption("Arunachal Bye-Law Compliance")

st.divider()

# --- STRUCTURAL DIMENSIONS ---
st.subheader("📐 Suggested Design Dimensions")
d1, d2 = st.columns(2)

def calc_box(liters, depth):
    m3 = liters / 1000
    side = math.sqrt(m3 / depth)
    return side, side, depth

with d1:
    st.markdown("**Separate Domestic Tank (RCC)**")
    l, w, d = calc_box(dom_liters, 1.8)
    st.code(f"{l:.2f}m (L) x {w:.2f}m (W) x {d:.2f}m (D)")

with d2:
    st.markdown("**Separate Fire Tank (Underground RCC)**")
    if total_fire_liters > 0:
        l, w, d = calc_box(ug_fire_liters, 2.5)
        st.code(f"{l:.2f}m (L) x {w:.2f}m (W) x {d:.2f}m (D)")
    else:
        st.write("No underground fire tank required for this height.")

st.divider()

# --- TECH REPORT ---
full_report = f"""
TECHNICAL WATER CALCULATION REPORT
PROJECT: {project}
----------------------------------
1. DOMESTIC TANK: {math.ceil(dom_liters)} Liters ({dom_mt:.2f} MT)
2. FIRE TANK:     {math.ceil(total_fire_liters)} Liters ({fire_mt:.2f} MT)
3. RWH TANK:      {math.ceil(rwh_liters)} Liters ({rwh_mt:.2f} MT)

*Fire Reserve is calculated based on NBC 2016 Table 7. 
*MT is Metric Tonnes (Weight).
"""
st.download_button("📥 Download Official Report", full_report, "Water_Report.txt")

st.warning("🚨 **Pro-Tip for Arunachal:** Because you have separate tanks, ensure the **Fire Tank** has its own 'Fire Brigade Inlet' connection near the main entrance so the fire truck can pump water into it easily.")
