
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <DHT.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

// ==================================================
// 1. WIFI
// ==================================================
#define WIFI_SSID "ROG12"
#define WIFI_PASSWORD "99234423"

// ==================================================
// 2. FIREBASE URLS
// ==================================================
const char* SENSOR_URL =
  "https://smart-polyhouse-aa502-default-rtdb.asia-southeast1.firebasedatabase.app/polyhouse/sensors.json";

const char* AI_URL =
  "https://smart-polyhouse-aa502-default-rtdb.asia-southeast1.firebasedatabase.app/polyhouse/predictions/esp32_commands.json";

// ==================================================
// 3. LCD
// ==================================================
#define LCD_SDA 21
#define LCD_SCL 22

LiquidCrystal_I2C lcd(0x27, 16, 2);

// ==================================================
// 4. DHT22 SENSORS
// ==================================================
#define TEMP1_PIN 18
#define TEMP2_PIN 19
#define DHT_TYPE DHT22

DHT dht1(TEMP1_PIN, DHT_TYPE);
DHT dht2(TEMP2_PIN, DHT_TYPE);

// ==================================================
// 5. SOIL MOISTURE SENSORS
// ==================================================
#define SOIL1_PIN 34
#define SOIL2_PIN 35

// ==================================================
// 6. ACTUATOR PINS
// ==================================================

// Relay directly connected to ESP32
#define HUMIDITY_FAN_PIN 12
#define IRRIGATION_PIN 14

// Signal output to ESP8266 D0
#define ESP8266_SIGNAL_PIN 25

// true = relay turns ON when GPIO is LOW
const bool RELAY_ACTIVE_LOW = true;

// ==================================================
// 7. TIMING
// ==================================================
const unsigned long SENSOR_INTERVAL = 3000;
const unsigned long COMMAND_INTERVAL = 1000;
const unsigned long WIFI_RETRY_INTERVAL = 5000;
const unsigned long LCD_INTERVAL = 2500;

unsigned long lastSensorSend = 0;
unsigned long lastCommandRead = 0;
unsigned long lastWiFiRetry = 0;
unsigned long lastLCDUpdate = 0;

// ==================================================
// 8. SENSOR VALUES
// ==================================================
float temperature1 = NAN;
float humidity1 = NAN;
float temperature2 = NAN;
float humidity2 = NAN;

int soil1Raw = 0;
int soil2Raw = 0;

// ==================================================
// 9. ACTUATOR STATES
// ==================================================
bool humidityFanState = false;
bool irrigationState = false;
bool motorFanState = false;

// ==================================================
// 10. RELAY CONTROL
// ==================================================
void setRelay(int pin, bool turnOn) {
  if (RELAY_ACTIVE_LOW) {
    digitalWrite(pin, turnOn ? LOW : HIGH);
  } else {
    digitalWrite(pin, turnOn ? HIGH : LOW);
  }
}

// GPIO 25 is NOT a relay.
// It sends a HIGH/LOW signal to ESP8266 D0.
void setESP8266MotorSignal(bool turnOn) {
  digitalWrite(ESP8266_SIGNAL_PIN, turnOn ? HIGH : LOW);
}

void turnAllActuatorsOff() {
  humidityFanState = false;
  irrigationState = false;
  motorFanState = false;

  setRelay(HUMIDITY_FAN_PIN, false);
  setRelay(IRRIGATION_PIN, false);
  setESP8266MotorSignal(false);

  Serial.println("All actuators OFF");
}

// ==================================================
// 11. WIFI CONNECTION
// ==================================================
void connectWiFi() {
  Serial.print("Connecting to Wi-Fi...");

  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  unsigned long startTime = millis();

  while (WiFi.status() != WL_CONNECTED &&
         millis() - startTime < 20000) {
    delay(500);
    Serial.print(".");
  }

  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\nWi-Fi connected!");
    Serial.print("IP address: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("\nWi-Fi connection failed.");
  }
}

// ==================================================
// 12. READ SENSORS
// ==================================================
void readSensors() {
  temperature1 = dht1.readTemperature();
  humidity1 = dht1.readHumidity();

  temperature2 = dht2.readTemperature();
  humidity2 = dht2.readHumidity();

  soil1Raw = analogRead(SOIL1_PIN);
  soil2Raw = analogRead(SOIL2_PIN);

  Serial.println("\n========== SENSOR DATA ==========");

  if (!isnan(temperature1))
    Serial.printf("Temperature 1: %.1f C\n", temperature1);
  else
    Serial.println("Temperature 1 reading failed");

  if (!isnan(humidity1))
    Serial.printf("Humidity 1: %.1f %%\n", humidity1);
  else
    Serial.println("Humidity 1 reading failed");

  if (!isnan(temperature2))
    Serial.printf("Temperature 2: %.1f C\n", temperature2);
  else
    Serial.println("Temperature 2 reading failed");

  if (!isnan(humidity2))
    Serial.printf("Humidity 2: %.1f %%\n", humidity2);
  else
    Serial.println("Humidity 2 reading failed");

  Serial.printf("Soil 1 raw: %d\n", soil1Raw);
  Serial.printf("Soil 2 raw: %d\n", soil2Raw);
}

// ==================================================
// 13. UPLOAD SENSOR DATA TO FIREBASE
// ==================================================
void uploadSensorData() {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("Wi-Fi disconnected. Sensor upload skipped.");
    return;
  }  

  JsonDocument doc;

  if (!isnan(temperature1))
    doc["temperature1"] = temperature1;

  if (!isnan(humidity1))
    doc["humidity1"] = humidity1;

  if (!isnan(temperature2))
    doc["temperature2"] = temperature2;

  if (!isnan(humidity2))
    doc["humidity2"] = humidity2;

  doc["soil_moisture_raw1"] = soil1Raw;
  doc["soil_moisture_raw2"] = soil2Raw;

  doc["humidity_fan_status"] = humidityFanState ? 1 : 0;
  doc["irrigation_status"] = irrigationState ? 1 : 0;
  doc["motor_fan_status"] = motorFanState ? 1 : 0;

  String jsonData;
  serializeJson(doc, jsonData);

  WiFiClientSecure client;
  client.setInsecure();

  HTTPClient http;
  http.setTimeout(5000);

  if (http.begin(client, SENSOR_URL)) {
    http.addHeader("Content-Type", "application/json");

    int httpCode = http.PUT(jsonData);

    if (httpCode >= 200 && httpCode < 300) {
      Serial.println("Sensor data uploaded successfully.");
    } else {
      Serial.printf("Sensor upload failed. HTTP: %d\n", httpCode);
      if (httpCode > 0)
        Serial.println(http.getString());
    }

    http.end();
  } else {
    Serial.println("Could not start sensor upload.");
  }
}

// ==================================================
// 14. READ COMMANDS FROM FIREBASE
// Expected keys:
// fan: 0 or 1
// irrigation: 0 or 1
// temperature: 0 or 1
// ==================================================
void readAICommands() {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("Wi-Fi disconnected. Cannot read commands.");
    return;
  }

  WiFiClientSecure client;
  client.setInsecure();

  HTTPClient http;
  http.setTimeout(5000);

  if (!http.begin(client, AI_URL)) {
    Serial.println("Could not start Firebase request.");
    return;
  }

  int httpCode = http.GET();

  if (httpCode >= 200 && httpCode < 300) {
    String response = http.getString();

    Serial.println("\n========== RAW FIREBASE JSON ==========");
    Serial.println(response);

    JsonDocument doc;
    DeserializationError error = deserializeJson(doc, response);

    if (error) {
      Serial.print("JSON parsing failed: ");
      Serial.println(error.c_str());
      http.end();
      return;
    }

    if (doc.isNull()) {
      Serial.println("Firebase returned null.");
      http.end();
      return;
    }

    // All three commands are required.
    if (!doc["fan"].is<int>() ||
        !doc["irrigation"].is<int>() ||
        !doc["temperature"].is<int>()) {
      Serial.println("ERROR: Missing or invalid command.");
      Serial.println("Expected fan, irrigation and temperature.");
      http.end();
      return;
    }

    // Read exact Firebase values.
    int fanCommand = doc["fan"].as<int>();
    int irrigationCommand = doc["irrigation"].as<int>();
    int temperatureCommand = doc["temperature"].as<int>();

    Serial.println("\n========== PARSED COMMANDS ==========");
    Serial.printf("Fan command: %d\n", fanCommand);
    Serial.printf("Irrigation command: %d\n", irrigationCommand);
    Serial.printf("Temperature command: %d\n", temperatureCommand);

    // Validate commands.
    if ((fanCommand != 0 && fanCommand != 1) ||
        (irrigationCommand != 0 && irrigationCommand != 1) ||
        (temperatureCommand != 0 && temperatureCommand != 1)) {
      Serial.println("ERROR: Commands must be 0 or 1.");
      http.end();
      return;
    }

    // Map Firebase commands to actuators.
    motorFanState = (fanCommand == 1);
    irrigationState = (irrigationCommand == 1);
    humidityFanState = (temperatureCommand == 1);

    // GPIO 25 sends signal to ESP8266 D0.
    setESP8266MotorSignal(motorFanState);

    // These two actuators use ESP32 relay outputs.
    setRelay(IRRIGATION_PIN, irrigationState);
    setRelay(HUMIDITY_FAN_PIN, humidityFanState);

    // Display actual commands and states.
    Serial.println("\n========== ACTUATOR STATUS ==========");
    Serial.printf("Humidity fan via ESP8266: %s\n",
                  motorFanState ? "ON" : "OFF");

    Serial.printf("Irrigation pump: %s\n",
                  irrigationState ? "ON" : "OFF");

    Serial.printf("Motor fan: %s\n",
                  humidityFanState ? "ON" : "OFF");

    Serial.printf("ESP32 GPIO25 output: %s\n",
                  motorFanState ? "HIGH" : "LOW");

  } else {
    Serial.printf("Firebase request failed. HTTP: %d\n", httpCode);

    if (httpCode > 0)
      Serial.println(http.getString());
  }

  http.end();
}

// ==================================================
// 15. LCD DISPLAY
// ==================================================
void displayLCD() {
  static uint8_t page = 0;
  static unsigned long lastPageChange = 0;

  unsigned long now = millis();

  if (now - lastPageChange >= LCD_INTERVAL) {
    lastPageChange = now;
    page = (page + 1) % 3;
  }

  char line1[17];
  char line2[17];

  if (page == 0) {
    snprintf(line1, sizeof(line1), "T1:%.1fC H:%.0f%%",
             temperature1, humidity1);

    snprintf(line2, sizeof(line2), "T2:%.1fC H:%.0f%%",
             temperature2, humidity2);
  }
  else if (page == 1) {
    snprintf(line1, sizeof(line1), "Soil 1:%d", soil1Raw);
    snprintf(line2, sizeof(line2), "Soil 2:%d", soil2Raw);
  }
  else {
    snprintf(line1, sizeof(line1), "Pump:%s Fan:%s",
             irrigationState ? "ON" : "OFF",
             motorFanState ? "ON" : "OFF");

    snprintf(line2, sizeof(line2), "Hum Fan:%s",
             humidityFanState ? "ON" : "OFF");
  }

  lcd.setCursor(0, 0);
  lcd.print("                ");
  lcd.setCursor(0, 0);
  lcd.print(line1);

  lcd.setCursor(0, 1);
  lcd.print("                ");
  lcd.setCursor(0, 1);
  lcd.print(line2);
}

// ==================================================
// 16. SETUP
// ==================================================
void setup() {
  Serial.begin(115200);
  delay(1000);

  // Configure outputs BEFORE connecting to Wi-Fi.
  pinMode(HUMIDITY_FAN_PIN, OUTPUT);
  pinMode(IRRIGATION_PIN, OUTPUT);
  pinMode(ESP8266_SIGNAL_PIN, OUTPUT);

  turnAllActuatorsOff();

  // LCD
  Wire.begin(LCD_SDA, LCD_SCL);
  lcd.init();
  lcd.backlight();

  lcd.setCursor(0, 0);
  lcd.print("Smart Polyhouse");
  lcd.setCursor(0, 1);
  lcd.print("Starting...");

  // Sensors
  analogReadResolution(12);
  analogSetPinAttenuation(SOIL1_PIN, ADC_11db);
  analogSetPinAttenuation(SOIL2_PIN, ADC_11db);

  dht1.begin();
  dht2.begin();

  Serial.println("\n==================================");
  Serial.println("SMART POLYHOUSE AUTOMATION");
  Serial.println("ESP32 + ESP8266 + Firebase");
  Serial.println("==================================");

  connectWiFi();

  readSensors();
  displayLCD();

  // Allow the first Firebase read immediately.
  lastCommandRead = millis() - COMMAND_INTERVAL;
}

// ==================================================
// 17. MAIN LOOP
// ==================================================
void loop() {
  unsigned long now = millis();

  // Wi-Fi reconnection
  if (WiFi.status() != WL_CONNECTED &&
      now - lastWiFiRetry >= WIFI_RETRY_INTERVAL) {

    lastWiFiRetry = now;

    turnAllActuatorsOff();

    Serial.println("Wi-Fi disconnected. Reconnecting...");
    WiFi.disconnect();
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  }

  // Read sensors and upload every 3 seconds.
  if (now - lastSensorSend >= SENSOR_INTERVAL) {
    lastSensorSend = now;

    readSensors();
    uploadSensorData();
  }

  // Read Firebase commands every second.
  if (WiFi.status() == WL_CONNECTED &&
      now - lastCommandRead >= COMMAND_INTERVAL) {

    lastCommandRead = now;
    readAICommands();
  }

  // Update LCD
  displayLCD();

  delay(10);
}
