# Talks to the StickS3, Joystick Hat, Mini Dual Button Unit, and VibraForge BLE.
# Everything that only works on the real device lives here.

import bluetooth
import esp32
import machine
from micropython import const
import time

import M5
from M5 import BtnA, BtnB, Imu, Lcd, Power, Speaker
from hardware import I2C, Pin
from hat import JoystickHat

import config
from signals import to_amount
import vibraforge

# MicroPython ubluetooth IRQ event IDs
_IRQ_SCAN_RESULT = const(5)
_IRQ_SCAN_DONE = const(6)
_IRQ_PERIPHERAL_CONNECT = const(7)
_IRQ_PERIPHERAL_DISCONNECT = const(8)
_IRQ_GATTC_SERVICE_RESULT = const(9)
_IRQ_GATTC_SERVICE_DONE = const(10)
_IRQ_GATTC_CHARACTERISTIC_RESULT = const(11)
_IRQ_GATTC_CHARACTERISTIC_DONE = const(12)
_IRQ_GATTC_DESCRIPTOR_RESULT = const(13)
_IRQ_GATTC_DESCRIPTOR_DONE = const(14)
_IRQ_GATTC_WRITE_DONE = const(17)
_IRQ_GATTC_NOTIFY = const(18)
_IRQ_MTU_EXCHANGED = const(21)

# One-byte skier->guide BLE notifications sent by VibraForge BOOT button
SKIER_EVT_SLEEP = const(2)
SKIER_EVT_WAKE = const(3)

# Non-blocking connection state machine
_STATE_IDLE = const(0)
_STATE_SCANNING = const(1)
_STATE_FOUND = const(2)
_STATE_CONNECTING = const(3)
_STATE_CONNECTED_WAIT = const(4)
_STATE_DISCOVER_SVC = const(5)
_STATE_DISCOVER_CHR = const(6)
_STATE_DISCOVER_DESC = const(7)
_STATE_ENABLE_NOTIFY = const(8)
_STATE_READY = const(9)

_CONNECT_SETTLE_MS = const(150)
_CONNECT_TIMEOUT_MS = const(5000)
_WRITE_TIMEOUT_MS = const(500)


def start():
    M5.begin()
    # The hat & Grove connector 5V power is off by default on the StickS3.
    Power.setExtOutput(True)
    if config.SPEAKER_ENABLED:
        try:
            Speaker.begin()
            Speaker.setVolume(config.SPEAKER_VOLUME)
        except Exception:
            pass


def start_watchdog():
    if not config.WATCHDOG_ENABLED:
        return None
    try:
        return machine.WDT(timeout=config.WATCHDOG_TIMEOUT_MS)
    except Exception:
        return None


def read_motion():
    """StickS3 motion sensor: (accel (x, y, z) in g, gyro (x, y, z) in deg/s), or None on error."""
    try:
        return Imu.getAccel(), Imu.getGyro()
    except Exception:
        return None


def read_battery():
    """(percent 0-100, usb_plugged_in) from the StickS3, or None if it can't be read."""
    try:
        return Power.getBatteryLevel(), Power.getVBUSVoltage() > 4000
    except Exception:
        return None


def reset_device():
    machine.reset()


class SpeakerCue:
    """Non-blocking tone & spoken-WAV queue for the StickS3 built-in 1W speaker."""

    def __init__(self):
        self._queue = []        # list of (play_at_ms, freq_hz, dur_ms)
        self._voice_queue = []  # list of WAV clip basenames under /flash/voice/

    def _schedule(self, now_ms, steps):
        if not config.SPEAKER_ENABLED:
            return
        self._voice_queue = []
        self._queue = []
        t = now_ms
        for freq, dur_ms, gap_ms in steps:
            self._queue.append((t, freq, dur_ms))
            t = time.ticks_add(t, dur_ms + gap_ms)

    def _play_wav_clip(self, clip_name):
        path = "/flash/voice/{}.wav".format(clip_name)
        Speaker.playWavFile(path)

    def play_voice(self, clip_names, now_ms, fallback_beeps=0):
        """Speak one or more WAV clips sequentially without blocking; fall back to beeps if missing."""
        if not config.SPEAKER_ENABLED or not clip_names:
            return
        self._queue = []
        self._voice_queue = list(clip_names)
        try:
            if hasattr(Speaker, "stop"):
                Speaker.stop()
            first = self._voice_queue.pop(0)
            self._play_wav_clip(first)
        except Exception:
            self._voice_queue = []
            if fallback_beeps > 0:
                self.play_plan_beeps(now_ms, fallback_beeps)
            elif fallback_beeps < 0:
                self.play_connected_chime(now_ms)

    def is_busy(self):
        if self._queue or self._voice_queue:
            return True
        try:
            return bool(Speaker.isPlaying())
        except Exception:
            return False

    def play_plan_beeps(self, now_ms, plan_num):
        """Play N crisp high-clarity chirps (1..5) to confirm the active plan blind."""
        self._schedule(now_ms, [(2600, 80, 90)] * int(plan_num))

    def play_connected_chime(self, now_ms):
        """Bright rising two-tone chime when BLE connects to the skier's Control Unit."""
        self._schedule(now_ms, [(2200, 90, 40), (3100, 120, 0)])

    def play_disconnect_alarm(self, now_ms):
        """Loud 2-second siren tuned to the StickS3 micro-speaker's 2.8-3.5 kHz peak."""
        steps = []
        for _ in range(4):
            steps.append((3400, 200, 40))
            steps.append((2600, 200, 40))
        self._schedule(now_ms, steps)

    def play_sleep_prompt_chime(self, now_ms):
        """Inquisitive 3-note chime suggesting opt-in sleep (double-tap BtnA within 10 s)."""
        self._schedule(now_ms, [(2000, 70, 40), (2600, 70, 40), (2000, 80, 0)])

    def play_fall_alarm(self, now_ms):
        """Rapid high-low warble, distinct from the link-lost siren, when a fall is detected."""
        steps = []
        for _ in range(6):
            steps.append((3000, 100, 30))
            steps.append((2200, 100, 30))
        self._schedule(now_ms, steps)

    def play_low_battery(self, now_ms):
        """Three slow descending tones followed by spoken 'Battery low.'"""
        self._schedule(now_ms, [(2400, 150, 80), (1900, 150, 80), (1500, 250, 0)])
        if config.SPEAKER_ENABLED:
            self._voice_queue = ["battery_low"]

    def play_sleep_chime(self, now_ms):
        """Descending two-tone chime confirming opt-in sleep."""
        self._schedule(now_ms, [(2600, 80, 40), (1800, 110, 0)])

    def play_wake_tick(self, now_ms):
        """Short crisp tick when waking from sleep."""
        self._schedule(now_ms, [(3000, 60, 0)])

    def play_no_link_bonk(self, now_ms):
        """Distinct low double-bonk when double-tap check sees no BLE connection."""
        self._schedule(now_ms, [(450, 140, 80), (450, 180, 0)])

    def play_stick_fault_beep(self, now_ms):
        """Distinct low triple-blip when Joystick HAT I2C fails for >= 300 ms."""
        self._schedule(now_ms, [(650, 70, 60)] * 3)

    def stop(self):
        self._queue = []
        self._voice_queue = []
        try:
            if hasattr(Speaker, "stop"):
                Speaker.stop()
        except Exception:
            pass

    def poll(self, now_ms):
        if self._queue:
            play_at, freq, dur_ms = self._queue[0]
            if time.ticks_diff(now_ms, play_at) >= 0:
                self._queue.pop(0)
                try:
                    Speaker.tone(freq, dur_ms)
                except Exception:
                    pass
            return
        if self._voice_queue:
            try:
                playing = bool(Speaker.isPlaying())
            except Exception:
                playing = False
            if not playing:
                nxt = self._voice_queue.pop(0)
                try:
                    self._play_wav_clip(nxt)
                except Exception:
                    self._voice_queue = []


def set_screen_awake(awake):
    try:
        if awake:
            if hasattr(Lcd, "wakeup"):
                Lcd.wakeup()
            Lcd.setBrightness(200)
        else:
            Lcd.setBrightness(0)
            if hasattr(Lcd, "sleep"):
                Lcd.sleep()
    except Exception:
        pass


def load_saved_settings(
    default_steer, default_stop, default_back_estop=1, default_speed=1, default_fall=1,
    max_steer=3, max_stop=2, max_back_estop=2, max_speed=3, max_fall=6,
):
    vals = [default_steer, default_stop, default_back_estop, default_speed, default_fall]
    try:
        nvs = esp32.NVS("ski")
        for idx, (key, hi) in enumerate((
            ("steer", max_steer),
            ("stopbtn", max_stop),
            ("bkestop", max_back_estop),
            ("speed", max_speed),
            ("fall", max_fall),
        )):
            try:
                v = nvs.get_u8(key)
                if 1 <= v <= hi:
                    vals[idx] = v
            except Exception:
                pass
    except Exception:
        pass
    return vals[0], vals[1], vals[2], vals[3], vals[4]


def save_settings(steer_mode, stop_button, both_back_estop=1, speed_mode=1, fall_mode=1):
    try:
        nvs = esp32.NVS("ski")
        nvs.set_u8("steer", int(steer_mode))
        nvs.set_u8("stopbtn", int(stop_button))
        nvs.set_u8("bkestop", int(both_back_estop))
        nvs.set_u8("speed", int(speed_mode))
        nvs.set_u8("fall", int(fall_mode))
        nvs.commit()
    except Exception:
        pass


class Controller:
    """Joystick HAT, StickS3 BtnA/BtnB, and Grove Mini Dual Button Unit."""

    def __init__(self):
        self.i2c = I2C(0, scl=Pin(config.JOYSTICK_SCL_PIN), sda=Pin(config.JOYSTICK_SDA_PIN), freq=100000)
        self.joystick = None
        # Mini Dual Button Unit (active-low on Grove Port A: GPIO 9 & 10)
        self.pin_top = Pin(config.DUAL_BTN_TOP_PIN, Pin.IN, Pin.PULL_UP)
        self.pin_bottom = Pin(config.DUAL_BTN_BOTTOM_PIN, Pin.IN, Pin.PULL_UP)

    def read(self):
        """
        Returns (x, y, click, btn_top, btn_bottom, btn_a, btn_b, joystick_ok).
        x and y go from -1.0 to 1.0, right and up positive.
        """
        M5.update()
        btn_a = BtnA.isPressed()
        btn_b = BtnB.isPressed()

        # Active-low buttons with internal pull-ups (reads False cleanly if unplugged)
        raw_top = (self.pin_top.value() == 0)
        raw_bottom = (self.pin_bottom.value() == 0)
        if config.DUAL_BTN_SWAP:
            btn_top, btn_bottom = raw_bottom, raw_top
        else:
            btn_top, btn_bottom = raw_top, raw_bottom

        try:
            if self.joystick is None:
                self.joystick = JoystickHat(self.i2c, config.JOYSTICK_I2C_ADDRESS)
            raw_x = self.joystick.get_x()
            raw_y = self.joystick.get_y()
            click = self.joystick.get_button_status()
        except Exception:
            self.joystick = None  # try to reconnect next time
            return 0.0, 0.0, False, btn_top, btn_bottom, btn_a, btn_b, False

        x = to_amount(raw_x, config.JOYSTICK_MAX_READING, config.JOYSTICK_DEADZONE)
        y = to_amount(raw_y, config.JOYSTICK_MAX_READING, config.JOYSTICK_DEADZONE)
        if config.JOYSTICK_FLIP_X:
            x = -x
        if config.JOYSTICK_FLIP_Y:
            y = -y
        return x, y, click, btn_top, btn_bottom, btn_a, btn_b, True


class VibraForgeLink:
    """
    BLE Central client for a VibraForge ESP32-S3 Control Unit (QT Py or Seeed XIAO).

    Keeps the BLE IRQ handler tiny and drives scanning, discovery, reconnection,
    and batched writes from poll() / update() in the main loop.
    """

    def __init__(self):
        self._service_uuid = bluetooth.UUID(config.VIBRAFORGE_SERVICE_UUID)
        self._char_uuid = bluetooth.UUID(config.VIBRAFORGE_CHAR_UUID)
        self._cccd_uuid = bluetooth.UUID(0x2902)
        self._service_uuid_le = vibraforge.uuid_to_le_bytes(config.VIBRAFORGE_SERVICE_UUID)
        self._target_names = config.VIBRAFORGE_NAMES

        self._state = _STATE_IDLE
        self._state_ms = time.ticks_ms()

        self._found_addr_type = None
        self._found_addr = None
        self._conn_handle = None
        self._svc_start = None
        self._svc_end = None
        self._char_handle = None
        self._cccd_handle = None
        self._desc_sent = False
        self._notify_sent = False
        self._rx_events = []

        self._write_in_flight = False
        self._write_ms = 0
        self._max_write_bytes = 18  # multiple of 3 fitting default 20-byte ATT payload
        self._pending_chunks = []
        self._last_sent = None
        self._last_keepalive_ms = 0

        self._ble = bluetooth.BLE()
        self._ble.active(True)
        self._ble.irq(self._irq)

    @property
    def is_connected(self):
        return self._state == _STATE_READY

    def _set_state(self, new_state):
        self._state = new_state
        self._state_ms = time.ticks_ms()

    def _reset_connection(self):
        self._found_addr_type = None
        self._found_addr = None
        self._conn_handle = None
        self._svc_start = None
        self._svc_end = None
        self._char_handle = None
        self._cccd_handle = None
        self._desc_sent = False
        self._notify_sent = False
        self._rx_events = []
        self._write_in_flight = False
        self._max_write_bytes = 18
        self._pending_chunks = []
        self._last_sent = None
        self._set_state(_STATE_IDLE)

    def _irq(self, event, data):
        if event == _IRQ_SCAN_RESULT:
            if self._state != _STATE_SCANNING:
                return
            addr_type, addr, adv_type, rssi, adv_data = data
            if vibraforge.adv_matches(adv_data, self._service_uuid_le, self._target_names):
                self._found_addr_type = addr_type
                self._found_addr = bytes(addr)
                self._set_state(_STATE_FOUND)

        elif event == _IRQ_SCAN_DONE:
            if self._state == _STATE_SCANNING:
                self._set_state(_STATE_IDLE)

        elif event == _IRQ_PERIPHERAL_CONNECT:
            conn_handle, addr_type, addr = data
            self._conn_handle = conn_handle
            self._svc_start = None
            self._svc_end = None
            self._char_handle = None
            self._set_state(_STATE_CONNECTED_WAIT)

        elif event == _IRQ_PERIPHERAL_DISCONNECT:
            self._reset_connection()

        elif event == _IRQ_GATTC_SERVICE_RESULT:
            conn_handle, start_handle, end_handle, uuid = data
            if conn_handle == self._conn_handle and uuid == self._service_uuid:
                self._svc_start = start_handle
                self._svc_end = end_handle

        elif event == _IRQ_GATTC_SERVICE_DONE:
            conn_handle, status = data
            if conn_handle != self._conn_handle:
                return
            if self._svc_start is not None and self._svc_end is not None:
                self._set_state(_STATE_DISCOVER_CHR)
            else:
                try:
                    self._ble.gap_disconnect(conn_handle)
                except Exception:
                    self._reset_connection()

        elif event == _IRQ_GATTC_CHARACTERISTIC_RESULT:
            conn_handle, def_handle, value_handle, properties, uuid = data
            if conn_handle == self._conn_handle and uuid == self._char_uuid:
                self._char_handle = value_handle

        elif event == _IRQ_GATTC_CHARACTERISTIC_DONE:
            conn_handle, status = data
            if conn_handle != self._conn_handle:
                return
            if self._char_handle is not None:
                self._last_sent = None
                self._write_in_flight = False
                self._cccd_handle = None
                self._desc_sent = False
                self._notify_sent = False
                self._set_state(_STATE_DISCOVER_DESC)
            else:
                try:
                    self._ble.gap_disconnect(conn_handle)
                except Exception:
                    self._reset_connection()

        elif event == _IRQ_GATTC_DESCRIPTOR_RESULT:
            conn_handle, dsc_handle, uuid = data
            if conn_handle == self._conn_handle and uuid == self._cccd_uuid:
                self._cccd_handle = dsc_handle

        elif event == _IRQ_GATTC_DESCRIPTOR_DONE:
            conn_handle, status = data
            if conn_handle != self._conn_handle:
                return
            if self._cccd_handle is not None:
                self._set_state(_STATE_ENABLE_NOTIFY)
            else:
                # Stock firmware without BLE2902 still works cleanly for motor writes
                self._set_state(_STATE_READY)

        elif event == _IRQ_GATTC_WRITE_DONE:
            conn_handle, value_handle, status = data
            if self._state == _STATE_ENABLE_NOTIFY:
                self._write_in_flight = False
                self._set_state(_STATE_READY)
                return
            self._write_in_flight = False
            if status != 0:
                # Failed write: drop remaining chunks & force immediate resend next tick
                self._pending_chunks = []
                self._last_sent = None

        elif event == _IRQ_GATTC_NOTIFY:
            conn_handle, value_handle, notify_data = data
            if conn_handle == self._conn_handle and notify_data:
                if len(self._rx_events) < 8:
                    self._rx_events.append(notify_data[0])

        elif event == _IRQ_MTU_EXCHANGED:
            conn_handle, mtu = data
            if conn_handle == self._conn_handle and mtu >= 23:
                usable = min(mtu - 3, 60)
                self._max_write_bytes = max(18, (usable // 3) * 3)

    def poll(self):
        """Advance BLE scan / connect / discovery state without blocking the main loop."""
        now = time.ticks_ms()
        elapsed = time.ticks_diff(now, self._state_ms)

        if self._state == _STATE_IDLE:
            try:
                self._set_state(_STATE_SCANNING)
                self._ble.gap_scan(5000, 30000, 30000, True)
            except Exception:
                self._set_state(_STATE_IDLE)

        elif self._state == _STATE_FOUND:
            try:
                self._ble.gap_scan(None)
            except Exception:
                pass
            try:
                self._set_state(_STATE_CONNECTING)
                self._ble.gap_connect(self._found_addr_type, self._found_addr)
            except Exception:
                self._reset_connection()

        elif self._state == _STATE_CONNECTING:
            if elapsed > _CONNECT_TIMEOUT_MS:
                try:
                    self._ble.gap_connect(None)
                except Exception:
                    pass
                self._reset_connection()

        elif self._state == _STATE_CONNECTED_WAIT:
            if elapsed >= _CONNECT_SETTLE_MS:
                try:
                    self._set_state(_STATE_DISCOVER_SVC)
                    self._ble.gattc_discover_services(self._conn_handle)
                except Exception:
                    try:
                        self._ble.gap_disconnect(self._conn_handle)
                    except Exception:
                        pass
                    self._reset_connection()

        elif self._state == _STATE_DISCOVER_SVC:
            if elapsed > _CONNECT_TIMEOUT_MS:
                try:
                    self._ble.gap_disconnect(self._conn_handle)
                except Exception:
                    pass
                self._reset_connection()

        elif self._state == _STATE_DISCOVER_CHR:
            if self._svc_start is not None:
                try:
                    start_h, end_h = self._svc_start, self._svc_end
                    self._svc_start = None
                    self._ble.gattc_discover_characteristics(self._conn_handle, start_h, end_h)
                except Exception:
                    self._reset_connection()
            elif elapsed > _CONNECT_TIMEOUT_MS:
                try:
                    self._ble.gap_disconnect(self._conn_handle)
                except Exception:
                    pass
                self._reset_connection()

        elif self._state == _STATE_DISCOVER_DESC:
            if not self._desc_sent:
                self._desc_sent = True
                try:
                    end_h = self._svc_end if (self._svc_end is not None and self._svc_end >= self._char_handle) else self._char_handle + 4
                    self._ble.gattc_discover_descriptors(self._conn_handle, self._char_handle, end_h)
                except Exception:
                    self._set_state(_STATE_READY)
            elif elapsed > 1500:
                self._set_state(_STATE_READY)

        elif self._state == _STATE_ENABLE_NOTIFY:
            if not self._notify_sent:
                self._notify_sent = True
                try:
                    self._ble.gattc_write(self._conn_handle, self._cccd_handle, b"\x01\x00", 1)
                except Exception:
                    self._set_state(_STATE_READY)
            elif elapsed > 1500:
                self._set_state(_STATE_READY)

        elif self._state == _STATE_READY:
            if self._write_in_flight and time.ticks_diff(now, self._write_ms) > _WRITE_TIMEOUT_MS:
                self._write_in_flight = False
                self._pending_chunks = []
                self._last_sent = None
            if not self._write_in_flight and self._pending_chunks:
                self._send_next_chunk(now)

    def _send_next_chunk(self, now):
        if self._state != _STATE_READY or not self._pending_chunks:
            return False
        chunk = self._pending_chunks.pop(0)
        try:
            self._ble.gattc_write(self._conn_handle, self._char_handle, chunk, 1)
            self._write_in_flight = True
            self._write_ms = now
            return True
        except Exception:
            self._write_in_flight = False
            self._pending_chunks = []
            self._last_sent = None
            return False

    def _queue_payload(self, payload, now):
        """Split any payload > _max_write_bytes on 3-byte boundaries so 6+ motors never fail."""
        step = self._max_write_bytes
        self._pending_chunks = [payload[i:i + step] for i in range(0, len(payload), step)]
        return self._send_next_chunk(now)

    def send_all_off(self):
        """Best-effort immediate stop of all configured motors (used on crash recovery)."""
        if self._state != _STATE_READY:
            return
        all_off = {name: 0 for name in config.MOTORS}
        payload = vibraforge.encode_batch(all_off, config.MOTORS, config.VIBRAFORGE_FREQ)
        if self._queue_payload(payload, time.ticks_ms()):
            self._last_sent = all_off

    def send_sleep(self):
        """
        Tell the skier's VibraForge Control Unit to stop motors & enter silent sleep.
        Returns True only if the command was actually handed to BLE; the caller retries otherwise.
        """
        if self._state != _STATE_READY or self._write_in_flight or self._pending_chunks:
            return False
        all_off = {name: 0 for name in config.MOTORS}
        payload = vibraforge.encode_batch(all_off, config.MOTORS, config.VIBRAFORGE_FREQ) + vibraforge.SLEEP_COMMAND
        if self._queue_payload(payload, time.ticks_ms()):
            self._last_sent = all_off
            return True
        return False

    def send_wake(self):
        """
        Tell the skier's VibraForge Control Unit to exit sleep immediately (re-arms disconnect
        failsafe and turns LED green even before the first turn command).
        """
        if self._state != _STATE_READY or self._write_in_flight or self._pending_chunks:
            return False
        return self._queue_payload(vibraforge.WAKE_COMMAND, time.ticks_ms())

    def pop_events(self):
        if not self._rx_events:
            return []
        evts = self._rx_events
        self._rx_events = []
        return evts

    def update(self, motor_strengths):
        """Send changed motor strengths in one batched BLE write (or resend all on keepalive)."""
        if self._state != _STATE_READY or self._write_in_flight or self._pending_chunks:
            return

        now = time.ticks_ms()
        keepalive_due = (
            config.VIBRAFORGE_KEEPALIVE_MS > 0
            and time.ticks_diff(now, self._last_keepalive_ms) >= config.VIBRAFORGE_KEEPALIVE_MS
        )

        if self._last_sent is None or keepalive_due:
            to_send = motor_strengths
        else:
            # Diff on quantized 0-15 duty so smooth analog jitter never spams BLE
            to_send = vibraforge.diff_motor_duties(motor_strengths, self._last_sent)

        if not to_send:
            return

        payload = vibraforge.encode_batch(to_send, config.MOTORS, config.VIBRAFORGE_FREQ)
        if not payload:
            return

        if self._queue_payload(payload, now):
            self._last_sent = dict(motor_strengths)
            if to_send is motor_strengths:
                self._last_keepalive_ms = now


class DummyLink:
    """Used when config.VIBRAFORGE_ENABLED is False (screen-only testing)."""

    is_connected = True

    def poll(self):
        pass

    def send_all_off(self):
        pass

    def send_sleep(self):
        return True

    def send_wake(self):
        return True

    def pop_events(self):
        return []

    def update(self, motor_strengths):
        pass
