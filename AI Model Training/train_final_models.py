import os
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# ============================================================
# LOAD MASTER DATASET
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET = os.path.join(
    BASE_DIR,
    "master_polyhouse_dataset_final.csv"
)

df = pd.read_csv(DATASET)

print("=" * 60)
print("SMART POLYHOUSE - FINAL AI MODEL TRAINING")
print("=" * 60)

print("\nDataset loaded successfully")
print("Rows:", len(df))
print("Columns:", list(df.columns))


# ============================================================
# COMMON INPUTS
# ============================================================

features = [
    "Temperature_C",
    "Humidity_pct",
    "Soil_Moisture_pct",
    "Light_Intensity"
]

print("\nAI Inputs:")
for feature in features:
    print("-", feature)


# ============================================================
# FUNCTION TO TRAIN MODEL
# ============================================================

def train_model(model_name, target_column, output_file):

    print("\n" + "=" * 60)
    print(f"TRAINING {model_name.upper()} MODEL")
    print("=" * 60)

    data = df[features + [target_column]].dropna()

    X = data[features]
    y = data[target_column]

    print("Training rows:", len(data))
    print("Target:", target_column)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42
    )

    model = RandomForestRegressor(
        n_estimators=300,
        random_state=42
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    mae = mean_absolute_error(
        y_test,
        predictions
    )

    rmse = mean_squared_error(
        y_test,
        predictions
    ) ** 0.5

    r2 = r2_score(
        y_test,
        predictions
    )

    print("\nResults:")
    print(f"MAE  : {mae:.2f}")
    print(f"RMSE : {rmse:.2f}")
    print(f"R²   : {r2:.3f}")

    model_path = os.path.join(
        BASE_DIR,
        output_file
    )

    features_path = os.path.join(
        BASE_DIR,
        output_file.replace(
            ".pkl",
            "_features.pkl"
        )
    )

    joblib.dump(
        model,
        model_path
    )

    joblib.dump(
        features,
        features_path
    )

    print("\nSaved:")
    print(output_file)
    print(
        output_file.replace(
            ".pkl",
            "_features.pkl"
        )
    )


# ============================================================
# MODEL 1 — IRRIGATION
# ============================================================

train_model(
    "Irrigation Time",
    "Irrigation_Time_Min",
    "final_irrigation_model.pkl"
)


# ============================================================
# MODEL 2 — FAN / VENTILATION
# ============================================================

train_model(
    "Fan / Ventilation",
    "Fan_Time_Min",
    "final_fan_model.pkl"
)


# ============================================================
# MODEL 3 — TARGET TEMPERATURE
# ============================================================

train_model(
    "Target Temperature",
    "Target_Temperature_C",
    "final_temperature_model.pkl"
)


# ============================================================
# COMPLETED
# ============================================================

print("\n" + "=" * 60)
print("ALL 3 FINAL MODELS TRAINED")
print("=" * 60)

print("""
Created models:

1. final_irrigation_model.pkl
2. final_fan_model.pkl
3. final_temperature_model.pkl

The three models use:

Temperature
Humidity
Soil Moisture
Light Intensity

as their input features.
""")