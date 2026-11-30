/*
 * =============================================================================
 * CPR (Crowd Pressure Radar) — ESP32 #1: TRANSMITTER + SERVO GATE + IR BEAM
 * =============================================================================
 * Exact Pin Map:
 *   LoRa SX1278 : SCK=18, MISO=19, MOSI=23, NSS=13, RST=27, DIO0=26 (3.3V)
 *   OLED 0x3C   : SDA=21, SCL=22 (3.3V)
 *   VL53L0X ToF : SDA=21, SCL=22 (3.3V)
 *   HLK-LD2410C : TX->16, RX->17, OUT=32 (5V VCC, Common GND)
 *   LDR Analog  : AO=34
 *   IR Beam     : GPIO 33 (INPUT_PULLUP)
 *   Gate Servo  : GPIO 25 (PWM 50Hz, 500-2400us)
 *
 * Automatic Gate Rules:
 *   - GREEN (Normal Flow)       -> AUTOMATICALLY OPENS TO 90° (Gate Open)
 *                                  (briefly closes if someone is actively breaking the beam)
 *   - AMBER (Caution Inflow)    -> METERS TO 45°
 *   - RED   (Emergency Lock)    -> LOCKS CLOSED TO 0°
 *   - Transition to GREEN       -> Instantly commands servo to 90° without waiting for sensor
 * =============================================================================
 */

#include <WiFi.h>
#include <HTTPClient.h>
#include <WiFiClientSecure.h>
#include <Wire.h>
#include <SPI.h>
#include <LoRa.h>
#include <ESP32Servo.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <Adafruit_VL53L0X.h>

// -----------------------------------------------------------------------------
// 1. WI-FI & BACKEND CONFIG (EDIT THESE BEFORE UPLOADING)
// -----------------------------------------------------------------------------
const char* WIFI_SSID    = "Subhu145";
const char* WIFI_PASS    = "subhansu";

// Use your PC's local IP or Render HTTPS URL
const char* BACKEND_BASE = "https://oaic-crowd.onrender.com";
const char* DEVICE_KEY   = "cpr-secret-key-2026";
const char* DEVICE_ID    = "cpr-esp32-tx-01";
const char* ZONE_ID      = "zone-entry-a";
const char* FW_VERSION   = "4.3.0";

// -----------------------------------------------------------------------------
// 2. HARDWARE PINS
// -----------------------------------------------------------------------------
#define LORA_SCK     18
#define LORA_MISO    19
#define LORA_MOSI    23
#define LORA_SS      13
#define LORA_RST     27
#define LORA_DIO0    26

#define HLK_OUT      32
#define HLK_RX       16
#define HLK_TX       17
#define LDR_PIN      34

#define IR_BEAM_PIN  33
#define SERVO_PIN    25

#define OLED_ADDR    0x3C

// Gate Angles
#define GATE_OPEN    90
#define GATE_METER   45
#define GATE_CLOSED  0

Adafruit_SSD1306 display(128, 64, &Wire, -1);
Adafruit_VL53L0X tof = Adafruit_VL53L0X();
Servo gateServo;

bool oledReady = false;
bool tofReady  = false;
bool loraReady = false;
bool registeredWithBackend = false;

// IR Beam Debounce Settings
const int debounceDelay = 80;
int lastReading = HIGH;
int stableState = HIGH;
unsigned long lastChangeTime = 0;
int currentServoAngle = -1;

unsigned long sequenceNumber = 0;
unsigned long lastLoopMs = 0;
unsigned long lastBackendMs = 0;
String dashboardAlertLevel = "GREEN";
String lastAppliedAlert = "";

// Helper for HTTP or HTTPS POST
int postJson(const String& url, const String& payload, String& responseOut) {
  HTTPClient http;
  WiFiClientSecure secureClient;
  bool isHttps = url.startsWith("https://");

  if (isHttps) {
    secureClient.setInsecure(); // Allow cloud HTTPS without root certificate bundle
    if (!http.begin(secureClient, url)) return -1;
  } else {
    if (!http.begin(url)) return -1;
  }

  http.setTimeout(6000);
  http.addHeader("Content-Type", "application/json");
  http.addHeader("x-device-key", DEVICE_KEY);

  int code = http.POST(payload);
  if (code > 0) {
    responseOut = http.getString();
  }
  http.end();
  return code;
}

void registerDevice() {
  if (WiFi.status() != WL_CONNECTED) return;

  String caps = "[\"HLK-LD2410C\",\"VL53L0X\",\"LDR\",\"SSD1306\",\"SERVO_BARRIER\",\"IR_BEAM\"";
  if (loraReady) caps += ",\"SX1278_LORA\"";
  caps += "]";

  String body = "{";
  body += "\"deviceId\":\"" + String(DEVICE_ID) + "\",";
  body += "\"zoneId\":\"" + String(ZONE_ID) + "\",";
  body += "\"role\":\"TRANSMITTER_SENSOR_ACTUATOR\",";
  body += "\"firmwareVersion\":\"" + String(FW_VERSION) + "\",";
  body += "\"ip\":\"" + WiFi.localIP().toString() + "\",";
  body += "\"capabilities\":" + caps;
  body += "}";

  String resp;
  int code = postJson(String(BACKEND_BASE) + "/api/hardware/register", body, resp);
  if (code >= 200 && code < 300) {
    registeredWithBackend = true;
    Serial.println("[WIFI] Registered with CPR Backend!");
  } else {
    Serial.printf("[WIFI] Register failed (HTTP %d)\n", code);
  }
}

void setGateAngle(int angle) {
  if (currentServoAngle != angle) {
    currentServoAngle = angle;
    gateServo.write(angle);
    Serial.printf("[GATE] >>> Servo Position: %d deg (%s) <<<\n", 
                  angle, 
                  angle == GATE_OPEN ? "OPEN" : (angle == GATE_METER ? "METERED" : "LOCKED/CLOSED"));
  }
}

void updateGateLogic(int irState) {
  // 1. RED Alert: Absolute Emergency Lockdown -> Gate Locked CLOSED at 0°
  if (dashboardAlertLevel == "RED") {
    setGateAngle(GATE_CLOSED);
    return;
  }

  // 2. AMBER Alert: Metered Flow -> Gate at 45° (or close if person actively in beam)
  if (dashboardAlertLevel == "AMBER") {
    if (irState == LOW) {
      setGateAngle(GATE_CLOSED);
    } else {
      setGateAngle(GATE_METER);
    }
    return;
  }

  // 3. GREEN Alert: Normal / Decreasing Crowd -> AUTOMATICALLY OPENS TO 90°
  // When beam is clear (HIGH), gate MUST OPEN to 90°.
  // If beam is broken (LOW) while entering, close temporarily to meter passage.
  if (irState == LOW) {
    setGateAngle(GATE_CLOSED);
  } else {
    setGateAngle(GATE_OPEN); // Automatically opens itself on Green!
  }
}

void sendHeartbeat(int presence, int distanceMm, int ldrRaw, int irState) {
  if (WiFi.status() != WL_CONNECTED) return;
  if (!registeredWithBackend) {
    registerDevice();
  }

  String tofVal = (distanceMm >= 0) ? String(distanceMm) : "null";
  String body = "{";
  body += "\"deviceId\":\"" + String(DEVICE_ID) + "\",";
  body += "\"zoneId\":\"" + String(ZONE_ID) + "\",";
  body += "\"uptimeSec\":" + String(millis() / 1000) + ",";
  body += "\"wifiRssi\":" + String(WiFi.RSSI()) + ",";
  body += "\"firmwareVersion\":\"" + String(FW_VERSION) + "\",";
  body += "\"actuators\":{";
  body += "\"servoAngle\":" + String(currentServoAngle) + ",";
  body += "\"servoStatus\":\"" + String(currentServoAngle == GATE_CLOSED ? "CLOSED" : (currentServoAngle == GATE_METER ? "METERED" : "OPEN")) + "\"";
  body += "},";
  body += "\"sensors\":{";
  body += "\"presenceDetected\":" + String(presence == 1 ? "true" : "false") + ",";
  body += "\"irBeamInterrupted\":" + String(irState == LOW ? "true" : "false") + ",";
  body += "\"radarEnergy\":" + String(presence ? 75 : 5) + ",";
  body += "\"radarOnline\":true,";
  body += "\"tofDistanceMm\":" + tofVal + ",";
  body += "\"tofOnline\":" + String(tofReady ? "true" : "false");
  body += "}}";

  String resp;
  int code = postJson(String(BACKEND_BASE) + "/api/hardware/heartbeat", body, resp);
  if (code >= 200 && code < 300) {
    String newAlert = dashboardAlertLevel;
    if (resp.indexOf("\"alertLevel\":\"RED\"") >= 0) {
      newAlert = "RED";
    } else if (resp.indexOf("\"alertLevel\":\"AMBER\"") >= 0) {
      newAlert = "AMBER";
    } else if (resp.indexOf("\"alertLevel\":\"GREEN\"") >= 0) {
      newAlert = "GREEN";
    }

    // Immediately trigger gate update if alert level transitioned (e.g. RED -> GREEN)
    if (newAlert != dashboardAlertLevel) {
      dashboardAlertLevel = newAlert;
      Serial.printf("[WIFI] Alert Level Transition: -> %s\n", dashboardAlertLevel.c_str());
      updateGateLogic(stableState);
    }

    Serial.printf("[WIFI] Heartbeat OK (%d) | Alert=%s | Gate=%d deg\n", 
                  code, dashboardAlertLevel.c_str(), currentServoAngle);
  } else {
    Serial.printf("[WIFI] Heartbeat error: HTTP %d\n", code);
  }
}

void setup() {
  Serial.begin(115200);
  delay(300);
  Serial.println("\n=== CPR ESP32 #1 TRANSMITTER + GATE BOOTING ===");

  pinMode(HLK_OUT, INPUT);
  pinMode(LDR_PIN, INPUT);
  pinMode(IR_BEAM_PIN, INPUT_PULLUP);

  // Initialize Servo Gate
  gateServo.setPeriodHertz(50);
  gateServo.attach(SERVO_PIN, 500, 2400);

  // Read initial IR beam state and set initial gate position (Default Open 90° on boot)
  stableState = digitalRead(IR_BEAM_PIN);
  lastReading = stableState;
  updateGateLogic(stableState);

  Wire.begin(21, 22);

  // 1. OLED
  oledReady = display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR);
  if (oledReady) {
    display.clearDisplay();
    display.setTextColor(SSD1306_WHITE);
    display.setTextSize(1);
    display.setCursor(0, 0);
    display.println("CPR TRANSMITTER");
    display.println("Subway Gate Active");
    display.println("Connecting Wi-Fi...");
    display.display();
  }
  Serial.println(oledReady ? "[OK] OLED 0x3C" : "[WARN] OLED not found");

  // 2. VL53L0X ToF
  tofReady = tof.begin();
  Serial.println(tofReady ? "[OK] VL53L0X ToF" : "[WARN] VL53L0X not found");

  // 3. LoRa SX1278 (433 MHz)
  SPI.begin(LORA_SCK, LORA_MISO, LORA_MOSI, LORA_SS);
  LoRa.setPins(LORA_SS, LORA_RST, LORA_DIO0);
  loraReady = LoRa.begin(433E6);
  if (loraReady) {
    LoRa.setTxPower(17);
    LoRa.setSpreadingFactor(7);
    LoRa.setSignalBandwidth(125E3);
    LoRa.setCodingRate4(5);
    Serial.println("[OK] LoRa SX1278 433MHz");
  } else {
    Serial.println("[WARN] LoRa not detected (Wi-Fi telemetry will still run)");
  }

  // 4. Wi-Fi Connection
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.print("[WIFI] Connecting");
  unsigned long startWait = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - startWait < 12000) {
    delay(400);
    Serial.print(".");
  }
  Serial.println();
  if (WiFi.status() == WL_CONNECTED) {
    Serial.print("[WIFI] Connected! IP: ");
    Serial.println(WiFi.localIP());
    registerDevice();
  } else {
    Serial.println("[WARN] Wi-Fi not connected yet (will retry automatically)");
  }

  Serial.println("CPR HARDWARE + GATE SERVO READY");
}

void loop() {
  // Continuous IR Sensor Reading & Debounce
  int reading = digitalRead(IR_BEAM_PIN);
  if (reading != lastReading) {
    lastChangeTime = millis();
    lastReading = reading;
  }
  if ((millis() - lastChangeTime) > debounceDelay) {
    if (reading != stableState) {
      stableState = reading;
      updateGateLogic(stableState);
    }
  }

  // Automatic transition check: if alert changed (or is GREEN and gate is not 90° while beam is clear), open gate!
  if (dashboardAlertLevel != lastAppliedAlert) {
    lastAppliedAlert = dashboardAlertLevel;
    updateGateLogic(stableState);
  } else if (dashboardAlertLevel == "GREEN" && stableState == HIGH && currentServoAngle != GATE_OPEN) {
    setGateAngle(GATE_OPEN); // Ensure gate opens when Green and clear
  }

  // Periodic Telemetry Loop (Every 1s)
  if (millis() - lastLoopMs < 1000) return;
  lastLoopMs = millis();

  // Read Sensors
  int presence = digitalRead(HLK_OUT);
  int ldrRaw   = analogRead(LDR_PIN);
  int distance = -1;

  if (tofReady) {
    VL53L0X_RangingMeasurementData_t measurement;
    tof.rangingTest(&measurement, false);
    if (measurement.RangeStatus != 4) {
      distance = measurement.RangeMilliMeter;
    }
  }

  sequenceNumber++;

  // Serial Monitor Output
  Serial.println("----------------------");
  Serial.printf("Seq: %lu | HLK: %s | ToF: %d mm | IR: %s | Gate: %d deg | Alert: %s\n",
                sequenceNumber,
                presence ? "PRESENT" : "CLEAR",
                distance,
                stableState == LOW ? "BLOCKED" : "CLEAR",
                currentServoAngle,
                dashboardAlertLevel.c_str());

  // Update OLED
  if (oledReady) {
    display.clearDisplay();
    display.setTextColor(SSD1306_WHITE);
    display.setTextSize(1);
    display.setCursor(0, 0);
    display.printf("CPR TX | %s\n", WiFi.status() == WL_CONNECTED ? "WIFI OK" : "NO WIFI");
    display.println("---------------------");
    display.setTextSize(2);
    display.printf("GATE:%s\n", currentServoAngle == GATE_CLOSED ? "LOCK(0)" : (currentServoAngle == GATE_METER ? "45D" : "OPEN(90)"));
    display.setTextSize(1);
    display.printf("RADAR:%s | IR:%s\n", presence ? "ON" : "OFF", stableState == LOW ? "CUT" : "OK");
    display.printf("ToF  :%s mm\n", distance >= 0 ? String(distance).c_str() : "N/A");
    display.printf("ALERT:%s (Servo %dD)\n", dashboardAlertLevel.c_str(), currentServoAngle);
    display.display();
  }

  // Broadcast LoRa Packet for ESP32 #2 Receiver (every 1s)
  if (loraReady) {
    String packet =
      "CPR," +
      String(sequenceNumber) + "," +
      String(ldrRaw) + "," +
      String(distance) + "," +
      String(presence) + "," +
      dashboardAlertLevel;

    LoRa.beginPacket();
    LoRa.print(packet);
    int res = LoRa.endPacket();
    Serial.printf("[LORA] %s -> %s\n", packet.c_str(), res == 1 ? "TX OK" : "TX FAIL");
  }

  // Wi-Fi Heartbeat to CPR Backend (every 3s)
  if (millis() - lastBackendMs >= 3000) {
    lastBackendMs = millis();
    if (WiFi.status() == WL_CONNECTED) {
      sendHeartbeat(presence, distance, ldrRaw, stableState);
    } else {
      static unsigned long lastRetryMs = 0;
      if (millis() - lastRetryMs >= 15000) {
        lastRetryMs = millis();
        Serial.printf("[WIFI] Still connecting (status=%d). Check 2.4GHz band & SSID/pass.\n", (int)WiFi.status());
        WiFi.disconnect(false);
        WiFi.begin(WIFI_SSID, WIFI_PASS);
      }
    }
  }
}
