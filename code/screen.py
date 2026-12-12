# Draws the wearer and their motors on the StickS3 screen.

from M5 import Lcd, Widgets

import config

WIDTH = 135
HEIGHT = 240
FONT = Widgets.FONTS.DejaVu18
LINE_HEIGHT = 22

# Screen areas for text: (x, y, width, height).
# The whole area is wiped before new text is drawn, so no old text is left behind.
PROFILE_AREA = (0, 0, WIDTH - 22, 28)          # profile name at the top
SIGNAL_AREA = (0, 172, WIDTH, HEIGHT - 172)    # active signal names under the body

# Connection dot in the top-right corner: green = connected, red = not.
LINK_DOT = (WIDTH - 11, 13, 6)                 # (x, y, radius)
LINK_OK_COLOR = 0x00C000
LINK_LOST_COLOR = 0xFF0000

# Battery in the top-right corner, beside the head: an icon that fills up,
# the percentage under it, and a lightning bolt to its left while plugged into USB.
BATTERY_AREA = (84, 28, WIDTH - 84, 36)       # wiped before each redraw
BATTERY_ICON = (105, 31, 24, 12)              # (x, y, width, height)
BATTERY_OK_COLOR = 0x00C000
BATTERY_LOW_COLOR = 0xFF0000
CHARGING_COLOR = 0xFFD000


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
    Lcd.drawCircle(67, 45, 15, c)                   # head
    Lcd.drawRoundRect(28, 64, 79, 106, 10, c)       # torso
    Lcd.drawLine(28, 70, 12, 135, c)                # left arm
    Lcd.drawLine(106, 70, 122, 135, c)              # right arm


def draw_motor(spot, strength):
    Lcd.fillCircle(spot["x"], spot["y"], config.MOTOR_RADIUS, motor_color(strength))
    Lcd.drawCircle(spot["x"], spot["y"], config.MOTOR_RADIUS, config.BODY_OUTLINE_COLOR)


def write_lines(lines, area, color):
    """Wipe a screen area, then write lines of text into it."""
    x, y, width, height = area
    Lcd.fillRect(x, y, width, height, config.BACKGROUND_COLOR)
    Lcd.setFont(FONT)
    Lcd.setTextSize(1)
    Lcd.setTextColor(color, config.BACKGROUND_COLOR)
    for row, line in enumerate(lines):
        Lcd.drawString(line, x + 3, y + 2 + row * LINE_HEIGHT)


def draw_link_dot(connected):
    x, y, radius = LINK_DOT
    Lcd.fillCircle(x, y, radius, LINK_OK_COLOR if connected else LINK_LOST_COLOR)


def draw_battery(percent, plugged_in):
    x, y, width, height = BATTERY_AREA
    Lcd.fillRect(x, y, width, height, config.BACKGROUND_COLOR)

    # Icon: outline, the little bump on the end, and a fill as long as the charge.
    x, y, width, height = BATTERY_ICON
    Lcd.drawRect(x, y, width, height, config.TEXT_COLOR)
    Lcd.fillRect(x + width, y + 3, 3, height - 6, config.TEXT_COLOR)
    fill_color = BATTERY_LOW_COLOR if percent <= config.BATTERY_LOW_PERCENT else BATTERY_OK_COLOR
    fill_width = (width - 4) * percent // 100
    Lcd.fillRect(x + 2, y + 2, fill_width, height - 4, fill_color)

    if plugged_in:   # lightning bolt left of the icon, made of two triangles
        bx = x - 13
        Lcd.fillTriangle(bx + 6, y - 1, bx, y + 7, bx + 5, y + 7, CHARGING_COLOR)
        Lcd.fillTriangle(bx + 4, y + 5, bx + 9, y + 5, bx + 2, y + 13, CHARGING_COLOR)

    # Percentage under the icon, lined up with its right end.
    text = str(percent) + "%"
    Lcd.setFont(Widgets.FONTS.DejaVu12)
    Lcd.setTextSize(1)
    Lcd.setTextColor(fill_color, config.BACKGROUND_COLOR)
    Lcd.drawString(text, x + width + 3 - Lcd.textWidth(text), y + height + 4)


def show_problems(problems):
    """Show config.py mistakes so they can be fixed without a computer log."""
    Lcd.fillScreen(config.BACKGROUND_COLOR)
    Lcd.setFont(Widgets.FONTS.DejaVu12)
    Lcd.setTextSize(1)
    Lcd.setTextColor(0xFF4040, config.BACKGROUND_COLOR)
    Lcd.drawString("Fix config.py:", 3, 3)
    Lcd.setTextColor(config.TEXT_COLOR, config.BACKGROUND_COLOR)
    y = 24
    for problem in problems:
        for start in range(0, len(problem), 14):   # wrap long lines
            Lcd.drawString(problem[start:start + 14], 3, y)
            y += 16
        y += 6


class Screen:
    """Only redraws what changed, so the screen doesn't flicker."""

    def __init__(self):
        Lcd.setRotation(0)
        self.motors = {}
        self.shown_battery = None

    def show_profile(self, profile):
        """Start again with a new profile: redraw the body, its motors and its name."""
        self.motors = profile["motors"]
        draw_body()
        write_lines([profile["name"]], PROFILE_AREA, config.TEXT_COLOR)
        self.shown_strengths = {}
        self.shown_names = None
        self.shown_connected = None
        if self.shown_battery is not None:      # the wipe erased it; put it back
            draw_battery(*self.shown_battery)

    def update(self, motor_strengths, signal_names, connected):
        for name, strength in motor_strengths.items():
            if self.shown_strengths.get(name) != strength:
                draw_motor(self.motors[name], strength)
                self.shown_strengths[name] = strength

        if signal_names != self.shown_names:
            write_lines(signal_names[:3], SIGNAL_AREA, config.TEXT_COLOR)
            self.shown_names = signal_names

        if connected != self.shown_connected:
            draw_link_dot(connected)
            self.shown_connected = connected

    def show_battery(self, percent, plugged_in):
        if (percent, plugged_in) != self.shown_battery:
            draw_battery(percent, plugged_in)
            self.shown_battery = (percent, plugged_in)
