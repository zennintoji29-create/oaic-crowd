/*
 * =============================================================================
 * CPR (Crowd Pressure Radar) — ESP32 #2: RECEIVER, TRAFFIC LED & PROGRESSIVE BUZZER
 * =============================================================================
 * 
 * IMPORTANT WIRING CONFLICT NOTICE FOR ESP32 #2:
 * In your original pin list, there were TWO GPIO collisions:
 *   1. LORA MOSI was on GPIO 23  AND  GREEN LED was on GPIO 23.
 *      -> Hardware SPI MOSI uses GPIO 23. Putting an LED on GPIO 23 corrupts LoRa!
 *   2. BUZZER was on GPIO 22     AND  RED LED was on GPIO 22.
 *      -> Sharing GPIO 22 makes the RED LED flash whenever YELLOW beeps the buzzer!
 * 
 * SAFE PIN MAPPING BELOW (Only 2 wires moved on Breadboard #2):
 * -----------------------------------------------------------------------------
 * 1. LORA SX1278 (Exact User Pins):
 *    - SCK   -> GPIO 18
 *    - MISO  -> GPIO 19
 *    - MOSI  -> GPIO 23
 *    - NSS   -> GPIO 13
 *    - RESET -> GPIO 27
 *    - DIO0  -> GPIO 26
 *    - VCC   -> 3.3V (STRICTLY 3.3V!)
 *    - GND   -> GND
 * 
 * 2. TRAFFIC / RGB LEDs (Common Cathode GND):
 *    - RED    -> GPIO 22 (Exact User Pin)
 *    - YELLOW -> GPIO 21 (Exact User Pin)
 *    - GREEN  -> GPIO 14 (Moved off GPIO 23 so LoRa SPI MOSI works cleanly!)
 * 
 * 3. PROGRESSIVE BUZZER:
 *    - Signal -> GPIO 25 (Moved off GPIO 22 so Yellow beeps don't blink Red LED!)
 *    - GND    -> GND
 * 
 * BEHAVIOUR (Synchronized with Dashboard Slider & YOLO Camera via Wi-Fi + LoRa):
 * - GREEN  (count < 5):     Green LED ON  | Buzzer: SILENT (OFF)
 * - YELLOW (5 <= count <10):Yellow LED ON | Buzzer: MID-RANGE PULSED WARNING
 * - RED    (count >= 10):   Red LED ON    | Buzzer: RAPID URGENT ALARM
 *   -> Alarm pulse speed scales faster as crowd rises (e.g., 10 -> 25 -> 50+)!
 * 
 * REQUIRED ARDUINO LIBRARIES:
 * - "LoRa" by Sandeep Mistry
 * - "ArduinoJson" by Benoit Blanchon
 * =============================================================================
 */

#include <WiFi.h>
#include <HTTPClient.h>
#include <SPI.h>
#include <LoRa.h>
#include <ArduinoJson.h>

// -----------------------------------------------------------------------------
// 1. NETWORK & DASHBOARD CONFIGURATION (UPDATE THESE BEFORE UPLOADING)
// -----------------------------------------------------------------------------
const char* WIFI_SSID = "Your_WiFi_Name";
const char* WIFI_PASS = "Your_WiFi_Password";

// Point this to your laptop's Local IP running backend (port 3000)
const char* DASHBOARD_STATUS_URL = "http://10.97.246.38:3000/api/esp32/status";

#define LORA_FREQ 433E6

// Set true if using a PASSIVE buzzer (needs tone frequency), false if ACTIVE buzzer module
#define BUZZER_IS_PASSIVE false

// -----------------------------------------------------------------------------
// 2. HARDWARE PIN DEFINITIONS
// -----------------------------------------------------------------------------
// LoRa SX1278 (Exact User Pins)
#define LORA_SCK    18
#define LORA_MISO   19
#define LORA_MOSI   23
#define LORA_NSS    13
#define LORA_RST    27
#define LORA_DIO0   26

// Traffic / RGB LED Pins
#define PIN_LED_RED     22
#define PIN_LED_YELLOW  21
#define PIN_LED_GREEN   14  // Safe GPIO (avoids GPIO 23 LoRa MOSI conflict)

// Buzzer Pin
#define PIN_BUZZER      25  // Safe GPIO (avoids GPIO 22 Red LED conflict)

// -----------------------------------------------------------------------------
// 3. STATE VARIABLES
// -----------------------------------------------------------------------------
bool loraOnline = false;
bool wifiOnline = false;

int    activeCount = 0;
String activeLed   = "GREEN";
String activeMode  = "AI_VISION_PRIMARY";
int    lastRssi    = 0;

unsigned long lastWifiPollMs  = 0;
unsigned long lastLoRaRxMs    = 0;
unsigned long lastWifiRxMs    = 0;
unsigned long lastBuzzerToggleMs = 0;
bool buzzerPinState = false;

// -----------------------------------------------------------------------------
// 4. LED & BUZZER CONTROL HELPERS
// -----------------------------------------------------------------------------
void updateTrafficLeds(const String& ledState) {
  digitalWrite(PIN_LED_RED,    (ledState == "RED")    ? HIGH : LOW);
  digitalWrite(PIN_LED_YELLOW, (ledState == "YELLOW") ? HIGH : LOW);
  digitalWrite(PIN_LED_GREEN,  (ledState == "GREEN")  ? HIGH : LOW);
}

void setBuzzerOutput(bool on, int freqHz) {
  buzzerPinState = on;
  if (BUZZER_IS_PASSIVE) {
    if (on) {
      tone(PIN_BUZZER, freqHz);
    } else {
      noTone(PIN_BUZZER);
    }
  } else {
    digitalWrite(PIN_BUZZER, on ? HIGH : LOW);
  }
}

/*
 * Non-blocking progressive buzzer engine:
 * - GREEN:  Buzzer strictly OFF.
 * - YELLOW: Mid-range warning pulse (140ms beep every 850ms -> 450ms as count rises 5..9).
 * - RED:    Rapid alarm pulse (scales dynamically faster from 10 -> 25 -> 50+).
 */
void runProgressiveBuzzer(unsigned long now) {
  if (activeLed == "GREEN" || activeCount < 5) {
    if (buzzerPinState) {
      setBuzzerOutput(false, 0);
    }
    return;
  }

  if (activeLed == "YELLOW" || (activeCount >= 5 && activeCount < 10)) {
    // Mid-range warning beep: interval shrinks from 850ms (count=5) to 450ms (count=9)
    int clamped = constrain(activeCount, 5, 9);
    unsigned long offInterval = map(clamped, 5, 9, 850, 450);
    unsigned long onDuration  = 140;

    if (buzzerPinState && (now - lastBuzzerToggleMs >= onDuration)) {
      setBuzzerOutput(false, 0);
      lastBuzzerToggleMs = now;
    } else if (!buzzerPinState && (now - lastBuzzerToggleMs >= offInterval)) {
      setBuzzerOutput(true, 1400); // 1.4 kHz mid-range warning pitch if passive
      lastBuzzerToggleMs = now;
    }
    return;
  }

  // RED STATE (count >= 10): Rapid alarm!
  // At count=10 -> 140ms ON / 140ms OFF
  // At count=25 -> 75ms ON / 75ms OFF
  // At count=50 -> 45ms ON / 45ms OFF (ultra-rapid urgent siren)
  int clampedRed = constrain(activeCount, 10, 50);
  unsigned long rapidInterval = map(clampedRed, 10, 50, 140, 45);

  if (now - lastBuzzerToggleMs >= rapidInterval) {
    setBuzzerOutput(!buzzerPinState, 2800); // 2.8 kHz piercing urgent pitch if passive
    lastBuzzerToggleMs = now;
  }
}

// -----------------------------------------------------------------------------
// 5. APPLY STATE & LOG UPDATES
// -----------------------------------------------------------------------------
void applyState(int count, String led, const String& mode, const String& source) {
  // Ensure consistent state derivation even if payload only carries count
  if (led != "RED" && led != "YELLOW" && led != "GREEN") {
    led = (count >= 10) ? "RED" : (count >= 5 ? "YELLOW" : "GREEN");
  }

  bool changed = (count != activeCount) || (led != activeLed) || (mode != activeMode);
  activeCount = count;
  activeLed   = led;
  activeMode  = mode;

  updateTrafficLeds(activeLed);

  if (changed) {
    Serial.print("[");
    Serial.print(source);
    Serial.print("] Count: ");
    Serial.print(activeCount);
    Serial.print(" | LED: ");
    Serial.print(activeLed);
    Serial.print(" | Mode: ");
    Serial.print(activeMode);
    if (source == "LORA RX") {
      Serial.print(" | RSSI: ");
      Serial.print(lastRssi);
      Serial.print(" dBm");
    }
    Serial.println();
  }
}

// -----------------------------------------------------------------------------
// 6. SETUP
// -----------------------------------------------------------------------------
void setup() {
  Serial.begin(115200);
  delay(400);

  Serial.println("\n========================================================");
  Serial.println("  CPR ESP32 #2 — RECEIVER, RGB TRAFFIC LED & BUZZER");
  Serial.println("========================================================");

  pinMode(PIN_LED_RED, OUTPUT);
  pinMode(PIN_LED_YELLOW, OUTPUT);
  pinMode(PIN_LED_GREEN, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);

  setBuzzerOutput(false, 0);

  // Quick boot lamp test (Green -> Yellow -> Red -> Off)
  updateTrafficLeds("GREEN");  delay(200);
  updateTrafficLeds("YELLOW"); delay(200);
  updateTrafficLeds("RED");    delay(200);
  updateTrafficLeds("GREEN");

  // Init LoRa SX1278
  SPI.begin(LORA_SCK, LORA_MISO, LORA_MOSI, LORA_NSS);
  LoRa.setPins(LORA_NSS, LORA_RST, LORA_DIO0);
  if (LoRa.begin(LORA_FREQ)) {
    loraOnline = true;
    Serial.println("[LORA] SX1278 Receiver Online @ 433 MHz!");
  } else {
    Serial.println("[LORA] ERROR: SX1278 Init Failed! Check NSS=13, RST=27, DIO0=26.");
  }

  // Init Wi-Fi link to Local Dashboard
  Serial.print("[WIFI] Connecting to ");
  Serial.println(WIFI_SSID);
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);

  unsigned long startWait = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - startWait < 8000) {
    delay(300);
    Serial.print(".");
  }

  if (WiFi.status() == WL_CONNECTED) {
    wifiOnline = true;
    Serial.println("\n[WIFI] Connected! IP: " + WiFi.localIP().toString());
  } else {
    wifiOnline = false;
    Serial.println("\n[WIFI] Offline — running purely on LoRa Link from ESP32 #1.");
  }
}

// -----------------------------------------------------------------------------
// 7. MAIN LOOP
// -----------------------------------------------------------------------------
void loop() {
  unsigned long now = millis();
  wifiOnline = (WiFi.status() == WL_CONNECTED);

  // 1. Check incoming LoRa packets from ESP32 #1 (Non-blocking)
  if (loraOnline) {
    int packetSize = LoRa.parsePacket();
    if (packetSize > 0) {
      String rxPayload = "";
      while (LoRa.available()) {
        rxPayload += (char)LoRa.read();
      }
      lastRssi = LoRa.packetRssi();
      lastLoRaRxMs = now;

      StaticJsonDocument<256> rxDoc;
      if (!deserializeJson(rxDoc, rxPayload)) {
        int c = rxDoc["c"] | 0;
        String l = rxDoc["l"] | "GREEN";
        String m = rxDoc["m"] | "HARDWARE_FAILOVER";
        applyState(c, l, m, "LORA RX");
      }
    }
  }

  // 2. Poll Local Dashboard directly via Wi-Fi every 300ms
  //    (If ESP32 #1 already sent a fresh LoRa failover packet within the last 1.5s while dashboard is off, LoRa keeps priority)
  if (wifiOnline && (now - lastWifiPollMs >= 300)) {
    lastWifiPollMs = now;
    HTTPClient http;
    http.begin(DASHBOARD_STATUS_URL);
    http.setTimeout(800);

    int code = http.GET();
    if (code == 200) {
      String body = http.getString();
      StaticJsonDocument<512> doc;
      if (!deserializeJson(doc, body)) {
        int c = doc["count"] | 0;
        String l = doc["led"] | "GREEN";
        String m = doc["mode"] | "AI_VISION_PRIMARY";
        lastWifiRxMs = now;
        applyState(c, l, m, "DASH WIFI");
      }
    }
    http.end();
  }

  // 3. Drive Progressive Non-blocking Buzzer based on current state & count
  runProgressiveBuzzer(now);
}
