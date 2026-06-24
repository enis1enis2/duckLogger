class KeyboardLED:
    def __init__(self, usb_host) -> None:
        # usb_host is an instance of USBHostHandler
        self.usb_host = usb_host
        self.led_mask = 0x00 # Bit 0=NumLock, 1=CapsLock, 2=ScrollLock
        self.num_lock = False
        self.caps_lock = False
        self.scrol_llock = False
    
    def _update_host(self):
        self.usb_host.send_led_report(self.led_mask)

    def toggle_numlock(self):
        # Bit 0 = Num Lock
        self.led_mask ^= 0x01
        self.num_lock = not self.num_lock
        self._update_host()

    def toggle_capslock(self):
        # Bit 1 = Caps Lock
        self.led_mask ^= 0x02
        self.caps_lock = not self.caps_lock
        self._update_host()

    def toggle_scrolllock(self):
        # Bit 2 = Scroll Lock
        self.led_mask ^= 0x04
        self.scrol_llock = not self.scrol_llock
        self._update_host()

    def update_led(self, frame) -> None:
        key_codes = [ key_code for key_code in frame[5:]]
        for code in key_codes:
            if code == 0x39: # CAPS LOCK
                self.toggle_capslock()
            elif code == 0x53: # NUM LOCK
                self.toggle_numlock()
            elif code == 0x57: # SCROLL LOCK
                self.toggle_scrolllock()
