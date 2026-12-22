# Sign of life: text on the screen, green/blue LEDs, a sound and a counter
# on the serial port.
import time

import cyberpi
import event


@event.start
def on_start():
    cyberpi.display.clear()
    cyberpi.display.show_label("Hello!", 16, "center")
    cyberpi.audio.play("hello")
    count = 0
    while True:
        count += 1
        cyberpi.led.on(0, 255, 0)
        time.sleep(0.5)
        cyberpi.led.on(0, 0, 255)
        time.sleep(0.5)
        print("tick", count)
