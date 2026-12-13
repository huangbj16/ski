# VibraForge BLE protocol helpers (pure Python, testable on a laptop).
#
# Matches BLE_peripheral_QTPyS3.ino and BLE_peripheral_XIAOESP32S3.ino:
#   - Service UUID:        f10016f6-542b-460a-ac8b-bbb0b2010599
#   - Characteristic UUID: f22535de-5375-44bd-8ca9-d0ea9ff9e410
#   - Payload: N * 3 bytes (one 3-byte frame per motor; no 60-byte padding needed)
#       byte1: ((chain & 0x0F) << 2) | (mode & 0x01)   chain 0-3, mode 1=start 0=stop
#       byte2: 0x40 | (addr & 0x3F)                    addr 0-15 on that chain
#       byte3: 0x80 | ((duty & 0x0F) << 3) | (freq & 0x07)

# Peak sine amplitude (%) for each VibraForge duty level 0-15 (from Vibration_Unit.c).
AMPLITUDE_PCT = (0, 1, 2, 3, 5, 6, 9, 12, 16, 21, 27, 35, 46, 59, 77, 100)

# Frequency table (Hz) for freq index 0-7 (from Vibration_Unit.c).
# Index 2 (170 Hz) is the resonant frequency of the standard LRA-X (JYLRA9595X).
FREQ_HZ = (123, 145, 170, 200, 235, 275, 322, 384)

# Special 3-byte control frames for the ski VibraForge Control Unit:
#   - 0xFF 0xFE 0x00: enter silent sleep mode (suppresses onDisconnect emergency buzz)
#   - 0xFF 0xFD 0x00: exit sleep mode immediately (re-arms disconnect failsafe + green LED)
# Both use byte1 = 0xFF so stock unmodified VibraForge firmware safely skips them.
SLEEP_COMMAND = bytes((0xFF, 0xFE, 0x00))
WAKE_COMMAND = bytes((0xFF, 0xFD, 0x00))

_AD_TYPE_UUID128_INCOMPLETE = 0x06
_AD_TYPE_UUID128_COMPLETE = 0x07
_AD_TYPE_NAME_SHORT = 0x08
_AD_TYPE_NAME_COMPLETE = 0x09


def strength_to_duty(strength):
    """Map 0-100 strength to VibraForge duty 0-15 using its actual amplitude curve."""
    if strength <= 0:
        return 0
    if strength >= 100:
        return 15
    best_idx = 1
    best_err = abs(AMPLITUDE_PCT[1] - strength)
    for idx in range(2, 16):
        err = abs(AMPLITUDE_PCT[idx] - strength)
        if err < best_err:
            best_err = err
            best_idx = idx
    return best_idx


def encode_motor(chain, addr, strength, freq=2):
    """Encode one VibraForge 3-byte motor command."""
    duty = strength_to_duty(strength)
    mode = 1 if duty > 0 else 0
    byte1 = ((chain & 0x0F) << 2) | mode
    byte2 = 0x40 | (addr & 0x3F)
    byte3 = 0x80 | ((duty & 0x0F) << 3) | (freq & 0x07)
    return bytes((byte1, byte2, byte3))


def encode_batch(motor_strengths, motors_cfg, freq=2):
    """Encode a {motor_name: strength} dict into a single N*3-byte BLE write."""
    payload = bytearray()
    for name, strength in motor_strengths.items():
        cfg = motors_cfg[name]
        payload.extend(encode_motor(cfg["chain"], cfg["addr"], strength, freq))
    return bytes(payload)


def diff_motors(current, previous):
    """Return only motors whose strength changed since `previous` (or all if None)."""
    if previous is None:
        return dict(current)
    changed = {}
    for name, strength in current.items():
        if previous.get(name) != strength:
            changed[name] = strength
    return changed


def diff_motor_duties(current, previous):
    """Return only motors whose quantized VibraForge duty (0-15) actually changed."""
    if previous is None:
        return dict(current)
    changed = {}
    for name, strength in current.items():
        prev_s = previous.get(name)
        if prev_s is None or strength_to_duty(prev_s) != strength_to_duty(strength):
            changed[name] = strength
    return changed


def uuid_to_le_bytes(uuid_str):
    """Convert a 128-bit UUID string to the 16-byte little-endian format used in BLE ads."""
    hex_str = uuid_str.replace("-", "")
    if len(hex_str) != 32:
        raise ValueError("Expected 128-bit UUID string")
    raw = bytes(int(hex_str[i:i + 2], 16) for i in range(0, 32, 2))
    return bytes(reversed(raw))


def adv_matches(adv_data, service_uuid_le, target_names):
    """
    Check whether a raw BLE advertising / scan-response payload matches VibraForge,
    either by 128-bit Service UUID (works for both QT Py and XIAO) or by device name.
    """
    n = len(adv_data)
    i = 0
    while i < n:
        length = adv_data[i]
        if length == 0:
            break
        end = i + 1 + length
        if end > n:
            break
        ad_type = adv_data[i + 1]
        val = adv_data[i + 2:end]

        if ad_type in (_AD_TYPE_UUID128_INCOMPLETE, _AD_TYPE_UUID128_COMPLETE):
            for offset in range(0, len(val) - 15, 16):
                if bytes(val[offset:offset + 16]) == service_uuid_le:
                    return True
        elif ad_type in (_AD_TYPE_NAME_SHORT, _AD_TYPE_NAME_COMPLETE):
            try:
                name = bytes(val).decode("utf-8")
            except Exception:
                name = ""
            if name in target_names:
                return True

        i = end
    return False


def check_motors(motors_cfg):
    """Validate VibraForge chain (0-3) and address (0-15) settings in config.MOTORS."""
    problems = []
    seen = {}
    for name, cfg in motors_cfg.items():
        if "chain" not in cfg or "addr" not in cfg:
            problems.append('Motor "{}" needs "chain" and "addr"'.format(name))
            continue
        chain = cfg["chain"]
        addr = cfg["addr"]
        if not isinstance(chain, int) or not 0 <= chain <= 3:
            problems.append('Motor "{}": chain must be 0-3'.format(name))
        if not isinstance(addr, int) or not 0 <= addr <= 15:
            problems.append('Motor "{}": addr must be 0-15'.format(name))
        key = (chain, addr)
        if key in seen:
            problems.append('Motors "{}" and "{}" share chain {}, addr {}'.format(seen[key], name, chain, addr))
        else:
            seen[key] = name
    return problems
