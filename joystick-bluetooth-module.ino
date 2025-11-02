#include <SoftwareSerial.h>
SoftwareSerial BT(10, 11); // RX, TX
const int SW_pin = 2;
const int VRx_pin = A1;
const int VRy_pin = A2;
void setup() {
  pinMode(SW_pin, INPUT_PULLUP);
  BT.begin(38400);
  Serial.begin(38400);
  Serial.println("Bluetooth Joystick Transmitter Ready");
}
void loop() {
  int xValue = analogRead(VRx_pin);
  int yValue = analogRead(VRy_pin);
  int swState = digitalRead(SW_pin);
  // Send data as comma-separated values
  BT.print(xValue);
  BT.print(",");
  BT.print(yValue);
  BT.print(",");
  BT.println(swState);
  // Optional: also print locally for debugging
  Serial.print("Sent: ");
  Serial.print(xValue);
  Serial.print(",");
  Serial.print(yValue);
  Serial.print(",");
  Serial.println(swState);
  delay(180);  // Adjust refresh rate
}