/*
 * =============================================================================
 * CPR (Crowd Pressure Radar) — ESP32 #1: TRANSMITTER & MULTI-SENSOR EDGE NODE
 * =============================================================================
 * 
 * HARDWARE PINOUT (Matches exact Breadboard 1 wiring):
 * 
 * 1. LORA SX1278 (SPI):
 *    - SCK   -> GPIO 18
 *    - MISO  -> GPIO 19
 *    - MOSI  -> GPIO 23
 *    - NSS   -> GPIO 13
 *    - RESET -> GPIO 27
 *    - DIO0  -> GPIO 26
 *    - VCC   -> 3.3V (STRICTLY 3.3V! Never 5V)
 *    - GND   -> GND
 * 
 * 2. OLED SSD1306 (0.96" I2C, 0x3C):
 *    - SDA   -> GPIO 21
 *    - SCL   -> GPIO 22
 *    - VCC   -> 3.3V
 *    - GND   -> GND
 * 
 * 3. TOF VL53L0X (Laser Ranging I2C, 0x29):
 *    - SDA   -> GPIO 21
 *    - SCL   -> GPIO 22
 *    - VIN   -> 3.3V
 *    - GND   -> GND
 * 
 * 4. HLK-LD2410C (24 GHz mmWave Radar):
 *    - TX (Module) -> ESP32 GPIO 16 (RX2)
 *    - RX (Module) -> ESP32 GPIO 17 (TX2)
 *    - OUT         -> ESP32 GPIO 32 (Digital Presence Pin)
 *    - VCC         -> External 5V
 *    - GND         -> Common GND (MUST share GND with ESP32!)
 * 
 * 5. LDR Light Sensor:
 *    - AO  -> GPIO 34 (Analog ADC1)
 *    - GND -> GND
 *    - VCC -> 3.3V
 * 
 * REQUIRED ARDUINO LIBRARIES (Install from Library Manager):
 * - "LoRa" by Sandeep Mistry
 * - "Adafruit GFX Library" & "Adafruit SSD1306"
 * - "Adafruit_VL53L0X"
 * - "ArduinoJson" by Benoit Blanchon
 * =============================================================================
 */

#include <WiFi.h>
#include <HTTPClient.h>
#include <SPI.h>
#include <LoRa.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <Adafruit_VL53L0X.h>
#include <ArduinoJson.h>

// -----------------------------------------------------------------------------
// 1. NETWORK & DASHBOARD CONFIGURATION (UPDATE THESE BEFORE UPLOADING)
// -----------------------------------------------------------------------------
const char* WIFI_SSID = "Your_WiFi_Name";
const char* WIFI_PASS = "Your_WiFi_Password";

// Point this to your laptop's Local IP running backend (port 3000)
const char* DASHBOARD_STATUS_URL  = "http://10.97.246.38:3000/api/esp32/status";
const char* DASHBOARD_SENSORS_URL = "http://10.97.246.38:3000/api/esp32/sensors";

// LoRa Frequency: 433E6 (Asia/India Ra-02 SX1278), 868E6 (EU), 915E6 (US)
#define LORA_FREQ 433E6

// -----------------------------------------------------------------------------
// 2. EXACT HARDWARE PIN DEFINITIONS
// -----------------------------------------------------------------------------
// LoRa SX1278
#define LORA_SCK    18
#define LORA_MISO   19
#define LORA_MOSI   23
#define LORA_NSS    13
#define LORA_RST    27
#define LORA_DIO0   26

// I2C Bus (OLED + VL53L0X)
#define I2C_SDA     21
#define I2C_SCL     22

// HLK-LD2410C Radar
#define RADAR_RX_PIN 16  // Connects to HLK TX
#define RADAR_TX_PIN 17  // Connects to HLK RX
#define RADAR_OUT_PIN 32 // Digital Presence pin

// LDR Sensor
#define LDR_AO_PIN   34

// -----------------------------------------------------------------------------
// 3. OBJECTS & STATE
// -----------------------------------------------------------------------------
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);
Adafruit_VL53L0X lox = Adafruit_VL53L0X();
HardwareSerial RadarSerial(2);

bool oledOnline = false;
bool tofOnline  = false;
bool loraOnline = false;
bool wifiOnline = false;

// Dashboard & Crowd State
int    dashCount  = 0;
String dashLed    = "GREEN";
String dashMode   = "AI_VISION_PRIMARY";
bool   inFailover = false;

// Local Physical Sensor Readings
uint16_t tofDistanceMm = 1850;
bool     radarPresence = false;
uint8_t  radarMoveEnergy = 0;
uint8_t  radarStatEnergy = 0;
int      ldrValue = 0;

unsigned long lastDashSuccessMs = 0;
unsigned long lastDashPollMs    = 0;
unsigned long lastSensorPostMs  = 0;
unsigned long lastLoRaTxMs      = 0;
unsigned long lastOledDrawMs    = 0;
unsigned long loraPacketCounter = 0;

int    lastSentCount = -1;
String lastSentLed   = "";

// -----------------------------------------------------------------------------
// 4. HLK-LD2410C SERIAL FRAME PARSER
// -----------------------------------------------------------------------------
void readRadarData() {
  // Always read fast hardware digital OUT pin as reliable presence baseline
  bool pinState = (digitalRead(RADAR_OUT_PIN) == HIGH);

  static uint8_t buf[32];
  static int idx = 0;

  while (RadarSerial.available()) {
    uint8_t b = RadarSerial.read();
    if (idx < 32) {
      buf[idx++] = b;
    } else {
      // Shift window
      memmove(buf, buf + 1, 31);
      buf[31] = b;
    }

    // Standard HLK-LD2410C reporting frame header: F4 F3 F2 F1 ... F8 F7 F6 F5
    if (idx >= 23 &&
        buf[0] == 0xF4 && buf[1] == 0xF3 && buf[2] == 0xF2 && buf[3] == 0xF1 &&
        buf[idx - 4] == 0xF8 && buf[idx - 3] == 0xF7 && buf[idx - 2] == 0xF6 && buf[idx - 1] == 0xF5) {
      uint8_t targetState = buf[8]; // 0=none, 1=move, 2=stat, 3=both
      radarMoveEnergy = buf[11];
      radarStatEnergy = buf[14];
      radarPresence = (targetState > 0) || pinState;
      idx = 0;
    } else if (idx >= 4 && buf[0] != 0xF4) {
      idx = 0; // Resync header
    }
  }

  if (!RadarSerial.available()) {
    radarPresence = pinState || (radarMoveEnergy > 25) || (radarStatEnergy > 25);
  }
}

// -----------------------------------------------------------------------------
// 5. READ VL53L0X TOF & LDR
// -----------------------------------------------------------------------------
void readTofAndLdr() {
  ldrValue = analogRead(LDR_AO_PIN); // 0 - 4095

  if (tofOnline) {
    VL53L0X_RangingMeasurementData_t measure;
    lox.rangingTest(&measure, false);
    if (measure.RangeStatus != 4 && measure.RangeMilliMeter < 3000) {
      tofDistanceMm = measure.RangeMilliMeter;
    } else {
      tofDistanceMm = 2000; // Out of close range
    }
  }
}

// -----------------------------------------------------------------------------
// 6. TRANSMIT PACKET OVER LORA SX1278 TO ESP32 #2
// -----------------------------------------------------------------------------
void transmitLoRaState(int count, const String& led, const String& mode) {
  if (!loraOnline) return;

  StaticJsonDocument<192> txDoc;
  txDoc["c"]   = count;
  txDoc["l"]   = led;
  txDoc["m"]   = mode;
  txDoc["t"]   = tofDistanceMm;
  txDoc["r"]   = radarPresence ? 1 : 0;
  txDoc["e"]   = max(radarMoveEnergy, radarStatEnergy);
  txDoc["ldr"] = ldrValue;

  String payload;
  serializeJson(txDoc, payload);

  LoRa.beginPacket();
  LoRa.print(payload);
  LoRa.endPacket();

  loraPacketCounter++;
  lastSentCount = count;
  lastSentLed   = led;

  Serial.print("[LORA TX #");
  Serial.print(loraPacketCounter);
  Serial.print("] Sent: ");
  Serial.println(payload);
}

// -----------------------------------------------------------------------------
// 7. OLED TELEMETRY RENDERER
// -----------------------------------------------------------------------------
void updateOledDisplay() {
  if (!oledOnline) return;

  display.clearDisplay();

  // Top Header Bar (Inverted)
  display.fillRect(0, 0, 128, 13, SSD1306_WHITE);
  display.setTextColor(SSD1306_BLACK);
  display.setTextSize(1);
  display.setCursor(3, 3);
  if (inFailover) {
    display.print("FAILOVER | RADAR EDGE");
  } else {
    display.print(wifiOnline ? "DASH LIVE | LORA TX" : "OFFLINE | RADAR ONLY");
  }

  // Main Count + State
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(2);
  display.setCursor(0, 17);
  display.print("CNT:");
  display.print(dashCount);
  display.setTextSize(1);
  display.setCursor(82, 21);
  display.print("[");
  display.print(dashLed);
  display.print("]");

  // Sensors Row 1: ToF + Radar
  display.setCursor(0, 38);
  display.print("ToF:");
  display.print(tofDistanceMm);
  display.print("mm  RAD:");
  display.print(radarPresence ? "DET" : "CLR");

  // Sensors Row 2: LDR + LoRa Pkts
  display.setCursor(0, 51);
  display.print("LDR:");
  display.print(ldrValue);
  display.print("  TX:#");
  display.print(loraPacketCounter);

  display.display();
}

// -----------------------------------------------------------------------------
// 8. SETUP
// -----------------------------------------------------------------------------
void setup() {
  Serial.begin(115200);
  delay(400);

  Serial.println("\n========================================================");
  Serial.println("  CPR ESP32 #1 — TRANSMITTER & SENSOR NODE");
  Serial.println("========================================================");

  pinMode(RADAR_OUT_PIN, INPUT);
  pinMode(LDR_AO_PIN, INPUT);

  // UART2 for HLK-LD2410C
  RadarSerial.begin(256000, SERIAL_8N1, RADAR_RX_PIN, RADAR_TX_PIN);

  // I2C for OLED & VL53L0X
  Wire.begin(I2C_SDA, I2C_SCL);

  if (display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    oledOnline = true;
    display.clearDisplay();
    display.setTextColor(SSD1306_WHITE);
    display.setTextSize(1);
    display.setCursor(8, 12);
    display.println("CPR TRANSMITTER #1");
    display.setCursor(8, 30);
    display.println("INIT LORA & SENSORS..");
    display.display();
    Serial.println("[OLED] SSD1306 Online (0x3C)");
  } else {
    Serial.println("[OLED] Warning: Not detected at 0x3C");
  }

  if (lox.begin()) {
    tofOnline = true;
    Serial.println("[TOF] VL53L0X Online (0x29)");
  } else {
    Serial.println("[TOF] Warning: VL53L0X not detected");
  }

  // LoRa SX1278 Init (SCK=18, MISO=19, MOSI=23, NSS=13)
  SPI.begin(LORA_SCK, LORA_MISO, LORA_MOSI, LORA_NSS);
  LoRa.setPins(LORA_NSS, LORA_RST, LORA_DIO0);
  if (LoRa.begin(LORA_FREQ)) {
    loraOnline = true;
    LoRa.setTxPower(17);
    Serial.println("[LORA] SX1278 Transmitter Online @ 433 MHz!");
  } else {
    Serial.println("[LORA] ERROR: SX1278 Init Failed! Check NSS=13, RST=27, DIO0=26, 3.3V.");
  }

  // Connect Wi-Fi to Local Dashboard
  Serial.print("[WIFI] Connecting to ");
  Serial.println(WIFI_SSID);
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);

  unsigned long wifiStart = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - wifiStart < 8000) {
    delay(300);
    Serial.print(".");
  }

  if (WiFi.status() == WL_CONNECTED) {
    wifiOnline = true;
    lastDashSuccessMs = millis();
    Serial.println("\n[WIFI] Connected! IP: " + WiFi.localIP().toString());
  } else {
    wifiOnline = false;
    Serial.println("\n[WIFI] Could not connect yet. Will retry & run autonomous LoRa.");
  }

  updateOledDisplay();
}

// -----------------------------------------------------------------------------
// 9. MAIN LOOP
// -----------------------------------------------------------------------------
void loop() {
  unsigned long now = millis();
  wifiOnline = (WiFi.status() == WL_CONNECTED);

  // 1. Always sample physical sensors
  readRadarData();
  if (now - lastSensorPostMs >= 200) {
    readTofAndLdr();
  }

  // 2. Poll Local Dashboard every 300ms
  if (wifiOnline && (now - lastDashPollMs >= 300)) {
    lastDashPollMs = now;
    HTTPClient http;
    http.begin(DASHBOARD_STATUS_URL);
    http.setTimeout(900);

    int code = http.GET();
    if (code == 200) {
      String body = http.getString();
      StaticJsonDocument<512> doc;
      if (!deserializeJson(doc, body)) {
        dashCount  = doc["count"] | 0;
        dashLed    = doc["led"] | "GREEN";
        dashMode   = doc["mode"] | "AI_VISION_PRIMARY";
        lastDashSuccessMs = now;
        inFailover = false;
      }
    }
    http.end();
  }

  // 3. Autonomous Hardware Failover if Dashboard/Wi-Fi drops > 4.5 seconds
  if (!wifiOnline || (now - lastDashSuccessMs > 4500)) {
    inFailover = true;
    dashMode = "HARDWARE_FAILOVER";

    // Estimate crowd state from local HLK-LD2410C + VL53L0X ToF + LDR
    if (tofOnline && tofDistanceMm < 350 && radarPresence) {
      dashCount = 15;
      dashLed   = "RED";
    } else if (radarPresence || (tofOnline && tofDistanceMm < 900)) {
      dashCount = 7;
      dashLed   = "YELLOW";
    } else {
      dashCount = 2;
      dashLed   = "GREEN";
    }
  }

  // 4. Push local physical sensor telemetry back to Backend every 1000ms
  if (wifiOnline && (now - lastSensorPostMs >= 1000)) {
    lastSensorPostMs = now;
    HTTPClient http;
    http.begin(DASHBOARD_SENSORS_URL);
    http.addHeader("Content-Type", "application/json");
    http.setTimeout(600);

    StaticJsonDocument<192> sensorDoc;
    sensorDoc["tofDistanceMm"] = tofDistanceMm;
    sensorDoc["radarEnergy"]   = (int)max(radarMoveEnergy, radarStatEnergy);
    sensorDoc["radarPresence"] = radarPresence;
    sensorDoc["ldrValue"]      = ldrValue;
    sensorDoc["loraLink"]      = loraOnline ? "TX_ACTIVE" : "OFFLINE";

    String outJson;
    serializeJson(sensorDoc, outJson);
    http.POST(outJson);
    http.end();
  }

  // 5. Transmit via LoRa immediately on change, or heartbeat every 400ms
  bool stateChanged = (dashCount != lastSentCount) || (dashLed != lastSentLed);
  if (stateChanged || (now - lastLoRaTxMs >= 400)) {
    lastLoRaTxMs = now;
    transmitLoRaState(dashCount, dashLed, dashMode);
  }

  // 6. Refresh OLED Display every 250ms
  if (now - lastOledDrawMs >= 250) {
    lastOledDrawMs = now;
    updateOledDisplay();
  }
}
