// علامة حياة: ومضتان سريعتان ثم استراحة، مع عدّاد على المنفذ التسلسلي.
// أرسل 1 لإشعال الضوء باستمرار، و0 للعودة إلى الوميض.

unsigned long count = 0;
bool steady = false;

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(9600);
  Serial.println(F("مرحبا من Arduino! البرنامج يعمل."));
}

void flash() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(100);
  digitalWrite(LED_BUILTIN, LOW);
  delay(150);
}

void loop() {
  if (Serial.available()) {
    char c = Serial.read();
    if (c == '1') steady = true;
    if (c == '0') steady = false;
  }
  if (steady) {
    digitalWrite(LED_BUILTIN, HIGH);
    delay(100);
    return;
  }
  flash();
  flash();
  delay(1000);
  Serial.print(F("نبضة "));
  Serial.println(++count);
}
