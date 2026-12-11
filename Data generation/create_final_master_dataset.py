import os
import numpy as np
import pandas as pd

# ============================================================
# FINAL SMART POLYHOUSE MASTER DATASET
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

OLD_DATASET = os.path.join(
    BASE_DIR,
    "master_polyhouse_dataset.csv"
)

OUTPUT_FILE = os.path.join(
    BASE_DIR,
    "master_polyhouse_dataset_final.csv"
)

print("=" * 65)
print("SMART POLYHOUSE - FINAL MASTER DATASET")
print("=" * 65)

# ------------------------------------------------------------
# Read existing real sensor distribution
# ------------------------------------------------------------

old = pd.read_csv(OLD_DATASET)

sensor_columns = [
    "Temperature_C",
    "Humidity_pct",
    "Soil_Moisture_pct",
    "Light_Intensity"
]

print("\nUsing sensor ranges from existing collected dataset.")

# Number of final records
N = 15000

rng = np.random.default_rng(42)

# ------------------------------------------------------------
# Generate sensor values within the observed project ranges
# ------------------------------------------------------------

temperature = rng.uniform(
    old["Temperature_C"].min(),
    old["Temperature_C"].max(),
    N
)

humidity = rng.uniform(
    old["Humidity_pct"].min(),
    old["Humidity_pct"].max(),
    N
)

# Generate soil moisture values across the full 0–100% range
soil_moisture = rng.uniform(0, 100, N)

light = rng.uniform(
    old["Light_Intensity"].min(),
    old["Light_Intensity"].max(),
    N
)

# ============================================================
# 1. IRRIGATION TIME
# ============================================================
# ============================================================
# 1. IRRIGATION TIME — BASED ONLY ON SOIL MOISTURE
# ============================================================

# Irrigation duration for each 10% moisture interval
moisture_levels = np.array([
    0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100
])

irrigation_times = np.array([
    25, 22, 19, 16, 13, 10, 7, 0, 0, 0, 0
])

# Calculate irrigation time using soil moisture only
irrigation_time = np.interp(
    soil_moisture,
    moisture_levels,
    irrigation_times
)

# Ensure irrigation stops at 70% moisture or above
irrigation_time = np.where(
    soil_moisture >= 70,
    0,
    irrigation_time
)

irrigation_time = np.clip(
    irrigation_time,
    0,
    25
)

# ============================================================
# 2. FAN / VENTILATION TIME
# ============================================================
#
# Higher temperature -> more ventilation
# Higher humidity -> more ventilation
# Higher light -> more ventilation
#
# Output:
# 0 to 120 minutes.
# ============================================================

temperature_stress = np.clip(
    (temperature - 24) / 12,
    0,
    1
)

humidity_stress = np.clip(
    (humidity - 60) / 31,
    0,
    1
)

light_stress = np.clip(
    (light - 400) / 577,
    0,
    1
)

fan_time = (
    5
    + 60 * temperature_stress
    + 35 * humidity_stress
    + 25 * light_stress
)

# Interaction: hot + humid needs stronger ventilation
fan_time += (
    20
    * temperature_stress
    * humidity_stress
)

# Natural variation
fan_time += rng.normal(0, 5, N)

# Cool + low-light conditions need little ventilation
fan_time = np.where(
    (temperature < 24) & (humidity < 70) & (light < 500),
    fan_time * 0.35,
    fan_time
)

fan_time = np.clip(
    fan_time,
    0,
    120
)

# ============================================================
# 3. TARGET TEMPERATURE
# ============================================================
#
# Tomato greenhouse target is represented as a control
# recommendation between 24 and 27 C.
#
# Hot conditions -> lower target
# Cool conditions -> slightly higher target
# ============================================================

target_temperature = (
    26
    - 1.2 * np.clip(
        (temperature - 28) / 8,
        0,
        1
    )
    + 0.8 * np.clip(
        (24 - temperature) / 8,
        0,
        1
    )
)

# Humidity adjustment
target_temperature += np.where(
    humidity > 80,
    -0.3,
    0
)

# Light adjustment
target_temperature += np.where(
    light > 800,
    -0.2,
    0
)

target_temperature += rng.normal(0, 0.15, N)

target_temperature = np.clip(
    target_temperature,
    24,
    27
)

# ============================================================
# CREATE FINAL DATASET
# ============================================================

final_df = pd.DataFrame({
    "Temperature_C": temperature.round(2),
    "Humidity_pct": humidity.round(2),
    "Soil_Moisture_pct": soil_moisture.round(2),
    "Light_Intensity": light.round(2),

    "Crop": "Tomato",

    "Irrigation_Time_Min": irrigation_time.round(2),
    "Fan_Time_Min": fan_time.round(2),
    "Target_Temperature_C": target_temperature.round(2),

    "Data_Source": "Combined real sensor ranges + project control dataset",
    "Label_Type": "Project-generated prototype labels"
})

# ------------------------------------------------------------
# Save
# ------------------------------------------------------------

final_df.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\nFinal dataset created successfully.")

print("\nRows:", len(final_df))

print("\nColumns:")
for column in final_df.columns:
    print("-", column)

print("\nOutput:")
print("master_polyhouse_dataset_final.csv")

# ------------------------------------------------------------
# Show ranges
# ------------------------------------------------------------

print("\nFINAL VALUE RANGES")
print("-" * 65)

for column in [
    "Temperature_C",
    "Humidity_pct",
    "Soil_Moisture_pct",
    "Light_Intensity",
    "Irrigation_Time_Min",
    "Fan_Time_Min",
    "Target_Temperature_C"
]:
    print(
        f"{column:28s}: "
        f"{final_df[column].min():.2f} -> "
        f"{final_df[column].max():.2f}"
    )

print("\n" + "=" * 65)
print("FINAL MASTER DATASET READY")
print("=" * 65)