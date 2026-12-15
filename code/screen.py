# Draws the wearer, motors, active Steering + Button Layout, BLE link status,
# and the 2-step Setup Mode screen on the StickS3 display (135x240).

from M5 import Lcd, Widgets

import config
import plans

WIDTH = 135
HEIGHT = 240
FONT = Widgets.FONTS.DejaVu18
SMALL_FONT = Widgets.FONTS.DejaVu12
LINE_HEIGHT = 22

# Screen areas for text: (x, y, width, height).
STATUS_AREA = (0, 0, WIDTH, 31)                # Line 1: "RABBIT OK", Line 2: "SQUEEZE+CLK"
SIGNAL_AREA = (0, 174, WIDTH, HEIGHT - 174)    # active signal names under the body


def blend(color_a, color_b, fraction):
    """Mix two 0xRRGGBB colours. fraction 0.0 gives color_a, 1.0 gives color_b."""
    result = 0
    for shift in (16, 8, 0):
        a = (color_a >> shift) & 0xFF
        b = (color_b >> shift) & 0xFF
        result |= int(a + (b - a) * fraction) << shift
    return result


def motor_color(strength):
    return blend(config.MOTOR_OFF_COLOR, config.MOTOR_ON_COLOR, strength / 100)


def draw_body():
    """The wearer seen from behind: head, torso and arms."""
    Lcd.fillScreen(config.BACKGROUND_COLOR)
    c = config.BODY_OUTLINE_COLOR
    Lcd.drawCircle(67, 47, 14, c)                   # head
    Lcd.drawRoundRect(28, 65, 79, 104, 10, c)       # torso
    Lcd.drawLine(28, 71, 12, 136, c)                # left arm
    Lcd.drawLine(106, 71, 122, 136, c)              # right arm


def draw_motor(name, strength):
    spot = config.MOTORS[name]
    Lcd.fillCircle(spot["x"], spot["y"], config.MOTOR_RADIUS, motor_color(strength))
    Lcd.drawCircle(spot["x"], spot["y"], config.MOTOR_RADIUS, config.BODY_OUTLINE_COLOR)


def write_lines(lines, area, color, font=FONT, line_height=LINE_HEIGHT):
    """Wipe a screen area, then write lines of text into it."""
    x, y, width, height = area
    Lcd.fillRect(x, y, width, height, config.BACKGROUND_COLOR)
    Lcd.setFont(font)
    Lcd.setTextSize(1)
    Lcd.setTextColor(color, config.BACKGROUND_COLOR)
    for row, line in enumerate(lines):
        Lcd.drawString(line, x + 3, y + 2 + row * line_height)


def show_problems(problems):
    """Show config.py mistakes so they can be fixed without a computer log."""
    Lcd.fillScreen(config.BACKGROUND_COLOR)
    Lcd.setFont(SMALL_FONT)
    Lcd.setTextSize(1)
    Lcd.setTextColor(0xFF4040, config.BACKGROUND_COLOR)
    Lcd.drawString("Fix config.py:", 3, 3)
    Lcd.setTextColor(config.TEXT_COLOR, config.BACKGROUND_COLOR)
    y = 24
    for problem in problems:
        for start in range(0, len(problem), 14):
            Lcd.drawString(problem[start:start + 14], 3, y)
            y += 16
        y += 6


class Screen:
    """Only redraws what changed, so the screen doesn't flicker."""

    def __init__(self):
        Lcd.setRotation(0)
        draw_body()
        self.shown_strengths = {}
        self.shown_names = None
        self.shown_status = None
        self.shown_setup = None
        self._in_setup = False

    def show_setup(self, step, draft_steer, draft_stop, draft_back_estop=1, draft_speed=1, draft_fall=1):
        """Render the 5-step Setup Mode screen (re-drawn only when selection changes)."""
        key = (step, draft_steer, draft_stop, draft_back_estop, draft_speed, draft_fall)
        if self._in_setup and key == self.shown_setup:
            return
        self._in_setup = True
        self.shown_setup = key

        Lcd.fillScreen(0x0A1024)
        Lcd.fillRect(0, 0, WIDTH, 28, 0x1E3A8A)
        Lcd.setFont(SMALL_FONT)
        Lcd.setTextSize(1)
        Lcd.setTextColor(0xFFFFFF, 0x1E3A8A)
        titles = {
            1: "SETUP 1/5: STEER",
            2: "SETUP 2/5: STOP",
            3: "SETUP 3/5: BK ESTP",
            4: "SETUP 4/5: SPEED",
            5: "SETUP 5/5: FALL",
        }
        Lcd.drawString(titles.get(step, "SETUP"), 4, 8)

        y = 38
        if step == 1:
            y = 36
            for idx in range(1, plans.NUM_STEER_MODES + 1):
                sel = (idx == draft_steer)
                fg = 0x00FF80 if sel else 0xA0A8B8
                prefix = "> " if sel else "  "
                Lcd.setTextColor(fg, 0x0A1024)
                Lcd.drawString(prefix + plans.STEER_LABELS[idx], 6, y)
                y += 22
            Lcd.setTextColor(0x88CCFF, 0x0A1024)
            hints = {
                1: ("3-tap hop d14-15", "L-L-R -> R-R-R"),
                2: ("Overlap swipe", "L->R / R->L d14-15"),
                3: ("L/R wrists d15", "E-Stop = both arms"),
                4: ("Steady phantom", "Power-law d10-15"),
                5: ("Dynamic pan 1Hz", "100ms rock L<->R"),
            }[draft_steer]
            y = 154
            for line in hints:
                Lcd.drawString(line, 6, y)
                y += 18
        elif step == 2:
            for idx in range(1, plans.NUM_STOP_BUTTONS + 1):
                sel = (idx == draft_stop)
                fg = 0x00FF80 if sel else 0xA0A8B8
                prefix = "> " if sel else "  "
                Lcd.setTextColor(fg, 0x0A1024)
                Lcd.drawString(prefix + plans.STOP_BTN_LABELS[idx], 6, y)
                y += 24
            Lcd.setTextColor(0xFFD060, 0x0A1024)
            y = 104
            for line in plans.STOP_BTN_SUMMARIES[draft_stop]:
                Lcd.drawString(line, 6, y)
                y += 18
        elif step == 3:
            for idx in range(1, plans.NUM_BACK_ESTOP_MODES + 1):
                sel = (idx == draft_back_estop)
                fg = 0x00FF80 if sel else 0xA0A8B8
                prefix = "> " if sel else "  "
                Lcd.setTextColor(fg, 0x0A1024)
                Lcd.drawString(prefix + "BOTH BACK: " + plans.BACK_ESTOP_LABELS[idx], 6, y)
                y += 26
            Lcd.setTextColor(0xFFD060, 0x0A1024)
            lines = ("Blue+Red squeeze", "also fires E-Stop") if draft_back_estop == 1 else ("Blue+Red squeeze", "just slows down")
            y = 114
            for line in lines:
                Lcd.drawString(line, 6, y)
                y += 18
        elif step == 4:
            for idx in range(1, plans.NUM_SPEED_MODES + 1):
                sel = (idx == draft_speed)
                fg = 0x00FF80 if sel else 0xA0A8B8
                prefix = "> " if sel else "  "
                Lcd.setTextColor(fg, 0x0A1024)
                Lcd.drawString(prefix + plans.SPEED_MODE_LABELS[idx], 6, y)
                y += 24
            Lcd.setTextColor(0xFFD060, 0x0A1024)
            lines = {
                1: ("Fast: weak d10", "Slow: strong d15"),
                2: ("Fast: Elbow->Wrst", "Slow: Wrst->Elbow"),
                3: ("Fast: d0 -> d15", "Slow: d15 -> d0"),
            }[draft_speed]
            y = 132
            for line in lines:
                Lcd.drawString(line, 6, y)
                y += 18
        else:
            for idx in range(1, plans.NUM_FALL_MODES + 1):
                sel = (idx == draft_fall)
                fg = 0x00FF80 if sel else 0xA0A8B8
                prefix = "> " if sel else "  "
                Lcd.setTextColor(fg, 0x0A1024)
                Lcd.drawString(prefix + plans.FALL_LABELS[idx], 6, y)
                y += 24

        Lcd.fillRect(0, 198, WIDTH, 42, 0x16213E)
        Lcd.setTextColor(0xE2E8F0, 0x16213E)
        Lcd.drawString("U/D:Pick L/R:Tab", 4, 204)
        Lcd.drawString("Side B: Save/Exit", 4, 221)

    def update(
        self, motor_strengths, signal_names, connected,
        steer_mode=1, stop_button=1, both_back_estop=1, sleeping=False,
    ):
        if self._in_setup:
            self._in_setup = False
            self.shown_setup = None
            draw_body()
            self.shown_strengths = {}
            self.shown_names = None
            self.shown_status = None

        for name, strength in motor_strengths.items():
            if self.shown_strengths.get(name) != strength:
                draw_motor(name, strength)
                self.shown_strengths[name] = strength

        if signal_names != self.shown_names:
            write_lines(signal_names[:3], SIGNAL_AREA, config.TEXT_COLOR)
            self.shown_names = list(signal_names)

        status_key = (steer_mode, stop_button, both_back_estop, connected, sleeping)
        if status_key != self.shown_status:
            steer_name = plans.STEER_LABELS.get(steer_mode, "S{}".format(steer_mode))
            stop_tag = "CLK" if stop_button == 1 else "M5"
            bk_tag = "+BK" if both_back_estop == 1 else ""
            if sleeping:
                line1, col = steer_name + " SLEEP", 0x8080FF
            elif connected:
                line1, col = steer_name + " OK", 0x00C000
            else:
                line1, col = steer_name + " NO LNK", 0xFF3030
            Lcd.fillRect(0, 0, WIDTH, 31, config.BACKGROUND_COLOR)
            Lcd.setFont(SMALL_FONT)
            Lcd.setTextSize(1)
            Lcd.setTextColor(col, config.BACKGROUND_COLOR)
            Lcd.drawString(line1, 3, 1)
            Lcd.setTextColor(0x90C8FF, config.BACKGROUND_COLOR)
            Lcd.drawString("STP:" + stop_tag + bk_tag, 3, 16)
            self.shown_status = status_key
