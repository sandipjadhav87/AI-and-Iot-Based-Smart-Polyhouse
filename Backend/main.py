
import os
import json
import joblib
import firebase_admin

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from firebase_admin import credentials, db
from huggingface_hub import hf_hub_download

# -----------------------------
# PATHS
# -----------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "Models")

# -----------------------------
# FIREBASE
# -----------------------------

# Use environment variable on deployment, or local service account file
firebase_credentials_json = os.environ.get("FIREBASE_SERVICE_ACCOUNT")

if firebase_credentials_json:
    cred = credentials.Certificate(
        json.loads(firebase_credentials_json)
    )
else:
    credentials_path = os.path.join(
        BASE_DIR,
        "Backend",
        "firebase-service-account.json"
    )
    cred = credentials.Certificate(credentials_path)

if not firebase_admin._apps:
    firebase_admin.initialize_app(
        cred,
        {
            "databaseURL": (
                "https://smart-polyhouse-aa502-default-rtdb."
                "asia-southeast1.firebasedatabase.app/"
            )
        }
    )

sensor_ref = db.reference("/polyhouse/sensors")
prediction_ref = db.reference("/polyhouse/predictions")

# -----------------------------
# LOAD AI MODELS FROM HUGGING FACE
# -----------------------------

MODEL_REPO = "sandip87/smart-polyhouse-ai-models"


def download_model(filename):
    return hf_hub_download(
        repo_id=MODEL_REPO,
        filename=filename,
        repo_type="model"
    )


irrigation_model = joblib.load(
    download_model("final_irrigation_model_compressed.pkl")
)

fan_model = joblib.load(
    download_model("final_fan_model_compressed.pkl")
)

temperature_model = joblib.load(
    download_model("final_temperature_model_compressed.pkl")
)

# -----------------------------
# FASTAPI
# -----------------------------

app = FastAPI(title="Smart Polyhouse AI")

allowed_origins = ["http://localhost:5173"]

frontend_url = os.environ.get("FRONTEND_URL")
if frontend_url:
    allowed_origins.append(frontend_url.rstrip("/"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "status": "online",
        "system": "Smart Polyhouse AI"
    }


@app.get("/api/predict")
def predict():

    # -----------------------------
    # READ SENSOR DATA FROM FIREBASE
    # -----------------------------

    sensor = sensor_ref.get()

    if not sensor:
        return {"error": "No sensor data found in Firebase"}

    # -----------------------------
    # TWO TEMPERATURE SENSORS
    # -----------------------------

    temperature1 = float(sensor.get("temperature1", 29.0))
    temperature2 = float(sensor.get("temperature2", 29.0))

    temperature = (temperature1 + temperature2) / 2

    # -----------------------------
    # TWO HUMIDITY SENSORS
    # -----------------------------

    humidity1 = float(sensor.get("humidity1", 56.0))
    humidity2 = float(sensor.get("humidity2", 56.0))

    humidity = (humidity1 + humidity2) / 2

    # -----------------------------
    # TWO SOIL MOISTURE SENSORS
    # -----------------------------

    raw_value1 = float(
        sensor.get("soil_moisture_raw1", 2000)
    )

    raw_value2 = float(
        sensor.get("soil_moisture_raw2", 2000)
    )

    # Temporary calibration values
    DRY_VALUE = 3500
    WET_VALUE = 1500

    def convert_soil_moisture(raw_value):
        moisture = (
            (DRY_VALUE - raw_value)
            / (DRY_VALUE - WET_VALUE)
        ) * 100

        return max(0, min(100, moisture))

    soil_moisture1 = convert_soil_moisture(raw_value1)
    soil_moisture2 = convert_soil_moisture(raw_value2)

    # Average soil moisture percentage
    soil_moisture = (
        soil_moisture1 + soil_moisture2
    ) / 2

    # -----------------------------
    # LIGHT INTENSITY
    # -----------------------------

    # Keep default value because no light sensor is integrated
    light_intensity = 600.0

    # -----------------------------
    # AI MODEL INPUT
    # Keep original feature order
    # -----------------------------

    features = [[
        temperature,
        humidity,
        soil_moisture,
        light_intensity
    ]]

    # -----------------------------
    # AI PREDICTIONS
    # -----------------------------

    irrigation_time = max(
        0.0,
        min(
            25.0,
            float(irrigation_model.predict(features)[0])
        )
    )

   # Exhaust fan prediction based on humidity
    if humidity < 20.0:
     fan_time = 0.0
    else:
     fan_time = max(
          0.0,
         float(fan_model.predict(features)[0])
        )

    target_temperature = max(
        0.0,
        float(temperature_model.predict(features)[0])
    )

    # -----------------------------
    # PUMP CONFIGURATION
    # -----------------------------

    pump_flow_lph = 40000
    pump_hp = 5

    # -----------------------------
    # PREDICTION DATA
    # Keep the existing frontend response
    # -----------------------------

    prediction = {
        "irrigation_time": round(irrigation_time, 2),
        "fan_time": round(fan_time, 2),
        "target_temperature": round(target_temperature, 2),
        "pump_hp": pump_hp,
        "pump_flow_lph": pump_flow_lph
    }

    
   # -----------------------------
    # ESP32 ON/OFF COMMANDS
    # -----------------------------

    TEMP = 24.0

    esp32_commands = {

        # Water pump - AI based
        "irrigation": 1 if irrigation_time > 0 else 0,

        # Exhaust fan - Humidity based
        "fan": 1 if fan_time > 0 else 0,

        # Cooling fan - Fixed temperature based
        "temperature": 1 if temperature > TEMP else 0

    }
    # -----------------------------
    # SAVE PREDICTIONS AND COMMANDS
    # -----------------------------

    firebase_output = {
        **prediction,
        "esp32_commands": esp32_commands
    }

    prediction_ref.set(firebase_output)

    print("Firebase output:", firebase_output)


    # -----------------------------
    # RETURN DATA TO FRONTEND
    # Do not change this response structure
    # -----------------------------

    return {
        "sensor_data": {
            "temperature": round(temperature, 2),
            "humidity": round(humidity, 2),
            "soil_moisture": round(soil_moisture, 2),
            "light_intensity": light_intensity
        },
        "prediction": prediction
    }

