import asyncio

# The usb.host module is available in ESP32-S3 MicroPython builds with USB Host support.
try:
    import usb.host
except ImportError:
    usb = None

class USBHostHandler:
    """
    Handles USB HID Host functionality for the ESP32-S3.
    Replaces the UART-based CH9350 module logic.
    """
    def __init__(self):
        self.queue = asyncio.Queue()
        self.keyboard_device = None
        self._initialized = False

    def _event_handler(self, device, event):
        # event 1: usb.host.EVENT_CONNECT
        # event 2: usb.host.EVENT_DISCONNECT
        if event == 1:
            # Automatically listen to the first connected device
            # In a production environment, you should check if it's a keyboard
            self.keyboard_device = device
            device.on_report(self._report_handler)
        elif event == 2:
            if self.keyboard_device == device:
                self.keyboard_device = None

    def _report_handler(self, device, report):
        """
        Callback for HID reports.
        report: 8-byte HID keyboard report [modifiers, reserved, key1, key2, key3, key4, key5, key6]
        """
        if len(report) >= 8:
            # Transform HID report to the 11-byte frame format used by DuckLogger
            # Header: 0x57 0xAB 0x01
            # Data: 8-byte HID report
            frame = bytearray(11)
            frame[0] = 0x57
            frame[1] = 0xAB
            frame[2] = 0x01
            frame[3:11] = report[:8]
            self.queue.put_nowait(frame)

    def start(self):
        """Initializes the USB Host stack."""
        if not self._initialized and usb is not None:
            try:
                usb.host.init(self._event_handler)
                self._initialized = True
            except Exception as e:
                print(f"Failed to initialize USB Host: {e}")

    async def get_frame(self):
        """Asynchronously waits for and returns the next keyboard frame."""
        return await self.queue.get()

    def send_led_report(self, led_mask):
        """
        Sends an Output report to the keyboard to set LED states.
        led_mask bits: 0=NumLock, 1=CapsLock, 2=ScrollLock
        """
        if self.keyboard_device:
            try:
                # report_type 2 = Output
                self.keyboard_device.send_report(bytes([led_mask]), report_id=0, report_type=2)
            except Exception as e:
                # Fail silently or log error
                pass
