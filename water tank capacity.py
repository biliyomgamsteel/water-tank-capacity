import math

def calculate_building_water_needs():
    print("--- Integrated Water Calculator (Arunachal Pradesh & NBC 2016) ---")
    
    # 1. DOMESTIC CALCULATION
    total_occupants = int(input("Enter total number of residents/occupants: "))
    lpcd = 135 # Standard for Residential as per NBC
    domestic_daily = total_occupants * lpcd
    # Storing 2 days of domestic reserve is recommended for hilly terrains
    domestic_storage = domestic_daily * 2 

    # 2. FIRE FIGHTING CALCULATION
    print("\n--- Fire Safety Parameters ---")
    height = float(input("Enter building height (m): "))
    floor_area = float(input("Enter typical floor area (sqm): "))
    
    if height <= 15 and floor_area <= 250:
        ug_fire = 0
        oh_fire = 5000
    elif height <= 15 and floor_area > 250:
        ug_fire = 50000
        oh_fire = 5000
    elif 15 < height <= 30:
        ug_fire = 75000
        oh_fire = 10000
    else:
        ug_fire = 100000
        oh_fire = 20000

    # 3. RAINWATER HARVESTING (RWH) - Arunachal Specific
    print("\n--- Rainwater Harvesting (RWH) ---")
    catchment_area = float(input("Enter rooftop/catchment area (sqm): "))
    # Average Annual Rainfall for Arunachal is approx 2500mm (2.5m)
    annual_rainfall = 2.5 
    runoff_coeff = 0.8 # For RCC/Sloped Corrugated Roofs
    
    # Formula: V = Area * Rainfall * Runoff Coeff
    total_harvest_potential = catchment_area * annual_rainfall * runoff_coeff * 1000 # in Liters
    
    # Bye-law Storage Requirement: Usually 5% of annual harvest or 20L/sqm of catchment
    rwh_storage_required = max((total_harvest_potential * 0.05), (catchment_area * 20))

    # FINAL TOTALS
    # Overhead (OH) usually holds 1/3 domestic + Fire OH
    total_oh_tank = (domestic_storage * 0.33) + oh_fire
    # Underground (UG) holds 2/3 domestic + Fire UG + RWH
    total_ug_tank = (domestic_storage * 0.67) + ug_fire + rwh_storage_required

    print("\n" + "="*50)
    print(f"CALCULATION SUMMARY")
    print("="*50)
    print(f"Daily Domestic Requirement:   {domestic_daily} Liters")
    print(f"Annual Rainwater Potential:   {total_harvest_potential:,.0f} Liters")
    print(f"Mandatory RWH Storage:        {math.ceil(rwh_storage_required)} Liters")
    print("-" * 50)
    print(f"REQUIRED OVERHEAD TANK:       {math.ceil(total_oh_tank)} Liters")
    print(f"REQUIRED UNDERGROUND TANK:    {math.ceil(total_ug_tank)} Liters")
    print("="*50)
    print("Note: In Arunachal (Seismic Zone V), ensure tanks are RC reinforced.")

if __name__ == "__main__":
    calculate_building_water_needs()
import streamlit as st
import math

st.set_page_config(page_title="Water Tank Calculator - Arunachal Pradesh", layout="centered")

st.title("🚰 Water Tank Capacity & RWH Calculator")
st.markdown("Based on **NBC 2016** and **Arunachal Pradesh Building Bye-Laws**.")

with st.sidebar:
    st.header("Input Parameters")
    occupancy = st.selectbox("Occupancy Type", ["Residential", "Office", "Hotel"])
    occupants = st.number_input("Total Number of Occupants", min_value=1, value=10)
    height = st.number_input("Building Height (m)", min_value=0.0, value=12.0)
    floor_area = st.number_input("Typical Floor Area (sqm)", min_value=0.0, value=200.0)
    catchment = st.number_input("Rooftop Catchment Area (sqm)", min_value=0.0, value=150.0)

# --- CALCULATIONS ---

# 1. Domestic
lpcd = 135 if occupancy == "Residential" else (45 if occupancy == "Office" else 180)
domestic_daily = occupants * lpcd
domestic_storage = domestic_daily * 2 # 2-day reserve

# 2. Fire Fighting (NBC Table 7)
ug_fire, oh_fire = 0, 0
if height <= 15:
    if floor_area <= 250: ug_fire, oh_fire = 0, 5000
    else: ug_fire, oh_fire = 50000, 5000
elif 15 < height <= 30:
    ug_fire, oh_fire = 75000, 10000
else:
    ug_fire, oh_fire = 100000, 20000

# 3. Rainwater (Arunachal Specific)
rainfall = 2.5 # 2500mm
rwh_potential = catchment * rainfall * 0.8 * 1000
rwh_storage = max((rwh_potential * 0.05), (catchment * 20))

# Totals
total_oh = (domestic_storage * 0.33) + oh_fire
total_ug = (domestic_storage * 0.67) + ug_fire + rwh_storage

# --- DISPLAY RESULTS ---

col1, col2 = st.columns(2)

with col1:
    st.metric("Overhead Tank", f"{math.ceil(total_oh)} Liters")
    st.caption("Includes 1/3 Domestic + Fire OH")

with col2:
    st.metric("Underground Tank", f"{math.ceil(total_ug)} Liters")
    st.caption("Includes 2/3 Domestic + Fire UG + RWH")

st.divider()

# --- TANK DIMENSIONS ---
st.subheader("📐 Recommended Tank Dimensions")
st.write("Assuming a standard depth for construction:")

def get_dims(liters, label):
    volume_m3 = liters / 1000
    depth = 1.5 if liters < 20000 else 2.5 # Standard depths
    area = volume_m3 / depth
    side = math.sqrt(area)
    return f"**{label}:** {side:.2f}m (L) x {side:.2f}m (W) x {depth:.2f}m (D)"

st.info(get_dims(total_oh, "Overhead Tank"))
st.info(get_dims(total_ug, "Underground Tank"))

st.warning("⚠️ Note: In Arunachal (Seismic Zone V), ensure RC reinforcement for all tanks.")
