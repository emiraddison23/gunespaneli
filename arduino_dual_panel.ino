const int panel1Pin = A0;
const int panel2Pin = A1;

const float Vref = 5.0;    // Arduino 5V
const int ADCmax = 1023;   // 10-bit ADC
const float scale = 1; // Sensör ölçeği 0-25V => 0-5V

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw1 = analogRead(panel1Pin);
  int raw2 = analogRead(panel2Pin);

  float voltage1 = raw1 * (Vref / ADCmax) * scale;
  float voltage2 = raw2 * (Vref / ADCmax) * scale;

  Serial.print("Panel 1 Voltaj: ");
  Serial.print(voltage1, 2);
  Serial.println(" V");

  Serial.print("Panel 2 Voltaj: ");
  Serial.print(voltage2, 2);
  Serial.println(" V");

  Serial.println("--------------------");
  delay(1000);
}

