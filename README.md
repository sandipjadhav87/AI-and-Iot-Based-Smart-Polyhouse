# 🌱 AI and IoT Based Smart Polyhouse

An intelligent agricultural automation system that integrates Artificial Intelligence, Internet of Things (IoT), cloud computing and real-time environmental monitoring to improve polyhouse management for tomato cultivation.

## 📌 Project Overview

The AI and IoT Based Smart Polyhouse is designed to monitor environmental conditions and automate agricultural operations using sensor data and machine learning models.

The system collects environmental parameters through sensors connected to an ESP32 microcontroller. The collected data is transmitted to Firebase Realtime Database and processed by a FastAPI backend integrated with trained Random Forest Regression models.

A React-based web dashboard displays environmental conditions, AI-generated recommendations and irrigation information.

## 🎯 Project Objectives

- Monitor environmental conditions in real time.
- Automate irrigation based on soil moisture.
- Manage humidity and ventilation.
- Monitor and control temperature.
- Generate agricultural recommendations using machine learning.
- Integrate hardware and software through cloud communication.
- Reduce unnecessary water consumption and manual intervention.
- Provide a user-friendly monitoring dashboard.

## ✨ Key Features

| Feature | Description |
|---|---|
| Real-Time Monitoring | Displays temperature, humidity and soil moisture |
| Smart Irrigation | Predicts the required irrigation duration |
| Intelligent Ventilation | Predicts exhaust fan operating duration |
| Temperature Management | Generates recommended target temperature |
| IoT Connectivity | ESP32-based wireless communication |
| Cloud Integration | Firebase Realtime Database |
| AI Prediction | Three independent Random Forest models |
| Web Dashboard | Interactive React-based monitoring interface |
| Historical Visualization | Graphical representation of sensor readings |
| Automated Control | Backend-generated actuator commands |

## 🏗️ System Architecture

```text
          POLYHOUSE ENVIRONMENT
                    |
                    v
          Environmental Sensors
                    |
                    v
                  ESP32
                    |
               Wi-Fi Network
                    |
                    v
         Firebase Realtime Database
                    |
                    v
              FastAPI Backend
                    |
        +-----------+-----------+
        |           |           |
        v           v           v
    Irrigation     Fan      Temperature
     AI Model    AI Model     AI Model
        |           |           |
        +-----------+-----------+
                    |
              AI Predictions
                    |
        +-----------+-----------+
        |                       |
        v                       v
   React Dashboard       Firebase Commands
                                |
                                v
                              ESP32
                                |
                                v
                        Relay and Actuators
                                |
                  +-------------+-------------+
                  |             |             |
                  v             v             v
              Water Pump   Exhaust Fan   Cooling Fan
```

## 🛠️ Technologies Used

### Hardware Technologies

| Component | Purpose |
|---|---|
| ESP32 | Microcontroller and wireless communication |
| DHT11 Sensor | Temperature and humidity measurement |
| Soil Moisture Sensor | Soil moisture measurement |
| Relay Module | Actuator switching |
| Water Pump | Irrigation |
| Exhaust Fan | Humidity and ventilation management |
| Cooling Fan | Temperature management |
| Polyhouse Prototype | Controlled agricultural environment |

### Software Technologies

| Technology | Purpose |
|---|---|
| Python | Backend and machine learning |
| FastAPI | REST API development |
| Uvicorn | Backend server |
| React.js | Frontend development |
| JavaScript | Dashboard functionality |
| HTML5 | Webpage structure |
| CSS3 | Dashboard styling |
| Vite | Frontend development and build tool |
| Recharts | Sensor data visualization |
| Lucide React | Dashboard icons |

### Artificial Intelligence and Machine Learning

| Technology | Purpose |
|---|---|
| Scikit-learn | Machine learning model development |
| Random Forest Regression | Numerical output prediction |
| Pandas | Dataset processing |
| NumPy | Numerical calculations |
| Joblib | Model serialization and loading |

### Cloud and Development Platforms

| Platform | Purpose |
|---|---|
| Firebase | Real-time database and IoT communication |
| Hugging Face Hub | Trained AI model storage |
| Netlify | Frontend hosting |
| Railway | Backend deployment platform |
| GitHub | Source code management |
| Git | Version control |
| Visual Studio Code | Development environment |

## 📊 Dataset Generation

The master dataset was prepared using publicly available agricultural reference datasets and project-specific mathematical control formulas.

### Reference Dataset Sources

| Dataset | Source |
|---|---|
| Edge IoT Predictive Irrigation Dataset | https://data.mendeley.com/datasets/jtsyb593fy/1 |
| BisCrop Greenhouse Tomato Dataset | https://zenodo.org/records/14823962 |
| Stuard Tomato Cultivation Dataset | https://data.mendeley.com/datasets/35wh56287y/2 |

Additional greenhouse, irrigation, soil and environmental datasets were also referenced.

### Dataset Generation Workflow

```text
Agricultural Reference Datasets
              |
              v
Initial Master Dataset
      12,000 Records
              |
              v
create_final_master_dataset.py
              |
              v
Environmental Range Extraction
              |
              v
Synthetic Sensor Data Generation
              |
              v
Mathematical Control Formulas
              |
              v
Final Master Dataset
      15,000 Records
              |
              v
Machine Learning Model Training
```

### Final Dataset Information

| Parameter | Description |
|---|---|
| Dataset Name | master_polyhouse_dataset_final.csv |
| Total Records | 15,000 |
| Total Columns | 10 |
| Input Features | 4 |
| Target Outputs | 3 |
| Crop | Tomato |
| Random Seed | 42 |
| File Format | CSV |

### Input Features

- Temperature in Celsius
- Relative humidity percentage
- Soil moisture percentage
- Light intensity

### Target Outputs

- Irrigation time in minutes
- Fan and ventilation time in minutes
- Recommended target temperature in Celsius

## 🧠 Machine Learning Models

The system uses three independent Random Forest Regression models.

Random Forest is a supervised ensemble learning algorithm that combines multiple decision trees to generate numerical predictions.

### Model Configuration

| Parameter | Configuration |
|---|---|
| Algorithm | Random Forest Regression |
| Learning Type | Supervised Learning |
| Number of Models | 3 |
| Decision Trees per Model | 300 |
| Total Decision Trees | 900 |
| Training Data | 80% |
| Testing Data | 20% |
| Random State | 42 |
| Evaluation Metrics | MAE, RMSE and R² |

### Model 1: Irrigation Time Prediction

Predicts the recommended irrigation duration.

The training target is generated primarily using soil moisture values and linear interpolation.

- Lower soil moisture results in longer irrigation.
- Higher soil moisture results in shorter irrigation.
- Irrigation stops at 70% soil moisture or above in the dataset generation rules.
- Prediction range: 0–25 minutes.

**Model file:** `final_irrigation_model_compressed.pkl`

### Model 2: Fan and Ventilation Prediction

Predicts the required ventilation duration based on environmental conditions.

The model considers temperature, humidity, soil moisture and light intensity as input features. Its training targets are generated using temperature, humidity and light intensity stress factors.

- Higher environmental stress increases ventilation requirements.
- Lower environmental stress reduces ventilation requirements.
- Dataset output range: 0–120 minutes.

**Model file:** `final_fan_model_compressed.pkl`

### Model 3: Target Temperature Prediction

Predicts a recommended temperature for the polyhouse environment.

The model learns project-defined temperature recommendations based on environmental conditions.

- Recommended target temperature range: 24–27°C.

**Model file:** `final_temperature_model_compressed.pkl`

### Model Training Workflow

```text
Final Master Dataset
         |
         v
Data Preprocessing
         |
         v
Feature and Target Selection
         |
         v
80:20 Train-Test Split
         |
         v
Random Forest Training
         |
         v
Model Prediction
         |
         v
MAE, RMSE and R² Evaluation
         |
         v
Model Serialization Using Joblib
         |
         v
Model Compression and Storage
         |
         v
Backend Integration
```

## ⚙️ Backend Development

The backend is developed using Python and FastAPI.

It acts as a communication layer between Firebase, the machine learning models and the frontend dashboard.

### Backend Responsibilities

- Connect to Firebase Realtime Database.
- Retrieve environmental sensor readings.
- Calculate average sensor values.
- Convert raw soil moisture readings into percentages.
- Prepare machine learning input features.
- Load trained models from Hugging Face Hub.
- Generate irrigation, ventilation and temperature predictions.
- Generate actuator control commands.
- Store predictions and commands in Firebase.
- Provide data to the frontend through REST APIs.

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend status |
| GET | `/api/predict` | Retrieve sensor data and generate AI predictions |
| GET | `/docs` | Interactive FastAPI documentation |
| GET | `/redoc` | Alternative API documentation |

## 🔥 Firebase Integration

Firebase Realtime Database is used as the cloud communication layer between hardware and software.

### Database Structure

```text
polyhouse/
|
+-- sensors/
|
+-- predictions/
|
+-- esp32_commands/
```

### Sensors

Stores environmental readings received from the ESP32.

### Predictions

Stores AI-generated irrigation duration, ventilation duration and target temperature.

### ESP32 Commands

Stores binary actuator control commands generated by the backend.

- `1` represents ON.
- `0` represents OFF.

The hardware firmware is responsible for reading and executing the commands.

## 💻 Frontend Dashboard

The frontend is developed using React.js, JavaScript, HTML and CSS.

The dashboard communicates with the FastAPI backend to display environmental readings and AI-generated recommendations.

### Dashboard Sections

| Section | Function |
|---|---|
| Dashboard | Real-time environmental overview |
| Crop Monitoring | Crop conditions and sensor readings |
| AI Insights | Machine learning recommendations |
| Irrigation Management | Irrigation duration and pump information |
| System Overview | System architecture and configuration |

### Dashboard Features

- Temperature monitoring
- Humidity monitoring
- Soil moisture monitoring
- Irrigation recommendations
- Ventilation recommendations
- Target temperature display
- Environmental trend graphs
- Responsive interface
- Automatic data refresh every 10 seconds

## 📁 Project Structure

```text
AI-and-Iot-Based-Smart-Polyhouse/
|
+-- Backend/
|   +-- main.py
|   +-- requirements.txt
|
+-- Frontend/
|   +-- index.html
|   +-- package.json
|   +-- package-lock.json
|   +-- src/
|       +-- main.jsx
|       +-- style.css
|
+-- Models/
|   +-- final_irrigation_model_compressed.pkl
|   +-- final_fan_model_compressed.pkl
|   +-- final_temperature_model_compressed.pkl
|
+-- README.md
```

Dataset preparation and model development files:

```text
create_final_master_dataset.py
master_polyhouse_dataset.csv
master_polyhouse_dataset_final.csv
train_final_models.py
```

## 🚀 Installation and Setup

### Prerequisites

- Python
- Node.js
- npm
- Git
- Firebase project
- Internet connection

### 1. Clone the Repository

```bash
git clone https://github.com/sandipjadhav87/AI-and-Iot-Based-Smart-Polyhouse.git
```

```bash
cd AI-and-Iot-Based-Smart-Polyhouse
```

### 2. Backend Setup

Navigate to the backend folder:

```powershell
cd Backend
```

Create a Python virtual environment:

```powershell
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\activate
```

Install required dependencies:

```powershell
pip install -r requirements.txt
```

### 3. Firebase Configuration

Create a Firebase project and enable Firebase Realtime Database.

Generate a Firebase service account credential file and configure it locally as:

```text
Backend/firebase-service-account.json
```

Alternatively, configure the complete service account JSON using the environment variable:

```text
FIREBASE_SERVICE_ACCOUNT
```

Never upload Firebase credentials to a public GitHub repository.

### 4. Run the Backend

```powershell
uvicorn main:app --reload
```

The backend runs locally at:

```text
http://127.0.0.1:8000
```

### 5. Frontend Setup

Open another terminal and navigate to the frontend directory:

```powershell
cd Frontend
```

Install frontend dependencies:

```powershell
npm install
```

Start the development server:

```powershell
npm run dev
```

The frontend is normally available at:

```text
http://localhost:5173
```

### 6. Generate the Dataset

Keep the original master dataset and generation script in the same directory.

Install the required libraries:

```powershell
pip install numpy pandas
```

Run the dataset generation script:

```powershell
python create_final_master_dataset.py
```

### 7. Train the AI Models

Install machine learning dependencies:

```powershell
pip install pandas scikit-learn joblib
```

Run the model training script:

```powershell
python train_final_models.py
```

The training script generates the trained model files and their corresponding input feature files.

## ☁️ Deployment Architecture

| Component | Deployment Platform |
|---|---|
| Frontend | Netlify |
| Backend | Railway |
| AI Models | Hugging Face Hub |
| Cloud Database | Firebase |
| Source Code | GitHub |

### Backend Deployment Command

```bash
uvicorn main:app --host 0.0.0.0 --port $PORT
```

### Frontend Build Command

```bash
npm run build
```

The generated frontend build directory is:

```text
dist/
```

For production deployment, configure the frontend API URL to point to the deployed backend and configure the backend CORS settings to allow the deployed frontend origin.

## 🌿 Complete System Workflow

1. Environmental sensors measure polyhouse conditions.
2. ESP32 collects temperature, humidity and soil moisture readings.
3. Sensor readings are transmitted to Firebase through Wi-Fi.
4. FastAPI retrieves sensor readings from Firebase.
5. The backend processes and prepares the input features.
6. Random Forest models generate agricultural recommendations.
7. Predictions are stored in Firebase.
8. Actuator control commands are generated.
9. ESP32 reads the commands for hardware control.
10. The React dashboard displays sensor readings and AI predictions.
11. The dashboard periodically requests updated data.

## 📈 Model Evaluation

The machine learning models are evaluated using the following regression metrics:

| Metric | Description |
|---|---|
| MAE | Mean Absolute Error |
| RMSE | Root Mean Squared Error |
| R² | Coefficient of Determination |

Lower MAE and RMSE values indicate lower prediction errors, while an R² value closer to 1 indicates a better fit to the evaluation dataset.

## 📋 Project Implementation

| Module | Status |
|---|---|
| Physical Polyhouse Prototype | Implemented |
| Environmental Monitoring | Implemented |
| IoT and Cloud Integration | Implemented |
| Dataset Generation | Implemented |
| Machine Learning Models | Implemented |
| Irrigation Management | Implemented |
| Humidity and Ventilation Management | Implemented |
| Temperature Management | Implemented |
| Backend and API Development | Implemented |
| Real-Time Dashboard | Implemented |
| System Integration | Prototype integrated |

## ⚠️ Current Limitations

- The final training dataset contains synthetic records generated using reference sensor ranges and project-defined control formulas.
- The AI recommendations require further validation using experimentally collected polyhouse data.
- Light intensity is currently supplied as a fixed backend input rather than a live sensor measurement.
- The exhaust fan model currently uses multiple environmental input features rather than humidity alone.
- The current cooling command uses a fixed temperature threshold.
- Dashboard historical readings initially include sample data.
- Reliable actuator timing, safety limits and fail-safe operation require hardware firmware validation.
- Production backend deployment requires sufficient memory for loading the trained models.

## 🔮 Future Scope

- Integration of a dedicated light intensity sensor.
- Collection of real-world agricultural training data.
- Humidity-specific ventilation model.
- Dynamic temperature control using AI recommendations.
- Weather forecasting integration.
- Mobile application development.
- Crop disease detection using computer vision.
- Support for multiple crop varieties.
- Solar-powered polyhouse automation.
- Advanced water consumption monitoring.
- Secure authentication and remote control.
- Large-scale commercial agricultural implementation.

## 👥 Project Team

| Team Member | Primary Contribution Areas |
|---|---|
| Sandip | Software development, artificial intelligence, backend integration and GitHub management |
| Shounak | IoT development, ESP32 programming, electronics and hardware integration |
| Shridhar | Hardware development, technical documentation and research paper preparation |
| Ganesh | Polyhouse prototype development, hardware integration and project documentation |

## 🎓 Conclusion

The AI and IoT Based Smart Polyhouse demonstrates the integration of machine learning, embedded systems, cloud computing and web technologies for intelligent agricultural automation.

The system provides real-time environmental monitoring, AI-generated agricultural recommendations and actuator control capabilities through an integrated hardware and software prototype.

This project establishes a foundation for sustainable, data-driven and automated agricultural management.

---

**AI + IoT + Agriculture = Smart Farming**
