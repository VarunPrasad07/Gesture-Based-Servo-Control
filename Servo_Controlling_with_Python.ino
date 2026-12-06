#include <ESP8266WiFi.h>
#include <WiFiUdp.h>
#include <Servo.h>

// ---------------- CONFIG ----------------
const char* WIFI_SSID = "YOUR_WIFI_SSID";
const char* WIFI_PASS = "YOUR_WIFI_PASSWORD";
const uint16_t UDP_PORT = 4210;

// Safe pins (avoid D3, D4, D8 - boot pins)
const uint8_t SERVO_PINS[5] = {D1, D2, D5, D6, D7};  // Thumb, Index, Middle, Ring, Little

// ---------------- GLOBALS ----------------
WiFiUDP udp;
Servo servos[5];
uint8_t currentAngle[5] = {255, 255, 255, 255, 255};  // force first write
uint8_t packet[16];

void setup() {
  Serial.begin(115200);

  for (int i = 0; i < 5; i++) {
    servos[i].attach(SERVO_PINS[i], 500, 2400);  // SG90/MG90 pulse range
    servos[i].write(0);
  }

  WiFi.mode(WIFI_STA);
  WiFi.setSleepMode(WIFI_NONE_SLEEP);  // lower latency
  WiFi.begin(WIFI_SSID, WIFI_PASS);

  Serial.print("Connecting");
  while (WiFi.status() != WL_CONNECTED) {
    delay(300);
    Serial.print(".");
  }

  Serial.println();
  Serial.print("NodeMCU IP: ");
  Serial.println(WiFi.localIP());

  udp.begin(UDP_PORT);
  Serial.printf("Listening UDP on port %d\n", UDP_PORT);
}
void loop() {
  int size = udp.parsePacket();
  if (size >= 5) {
    udp.read(packet, sizeof(packet));

    // ---- DEBUG LINE (add here) ----
    Serial.printf("RX: %d %d %d %d %d\n", packet[0], packet[1], packet[2], packet[3], packet[4]);

    for (int i = 0; i < 5; i++) {
      uint8_t angle = constrain(packet[i], 0, 180);
      if (angle != currentAngle[i]) {
        servos[i].write(angle);
        currentAngle[i] = angle;
      }
    }
  }

  if (WiFi.status() != WL_CONNECTED) {
    WiFi.reconnect();
    delay(500);
  }
}
