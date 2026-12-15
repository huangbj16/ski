# Ski guide controller: 3-Step spoken+visual Setup Mode (Steering + Buttons + Fall Detect),
# Dual Button Unit, BLE VibraForge link, audio-first feedback, auto-off screen, and opt-in sleep.
#   Short-press side button B: enter 3-Step Setup Mode (spoken + on-screen) and step to Save & Exit.
#   Hold side button B (>1.5 s): simulate a lost connection.

import sys
import time

import config
import battery
import device
import falls
import plans
import screen
import vibraforge


def run():
    device.start()

    problems = vibraforge.check_motors(config.MOTORS) + falls.check_settings(config)
    if problems:
        device.set_screen_awake(True)
        screen.show_problems(problems)
        return

    controller = device.Controller()
    link = device.VibraForgeLink() if config.VIBRAFORGE_ENABLED else device.DummyLink()
    speaker = device.SpeakerCue()
    display = screen.Screen()
    wdt = device.start_watchdog()
    default_fall = plans.fall_mode_from_name(config.FALL_DETECTOR)
    start_steer, start_stop, start_back_estop, start_speed, start_fall = device.load_saved_settings(
        config.DEFAULT_STEER_MODE,
        config.DEFAULT_STOP_BUTTON,
        config.DEFAULT_BOTH_BACK_ESTOP,
        config.DEFAULT_SPEED_MODE,
        default_fall,
        plans.NUM_STEER_MODES,
        plans.NUM_STOP_BUTTONS,
        plans.NUM_BACK_ESTOP_MODES,
        plans.NUM_SPEED_MODES,
        plans.NUM_FALL_MODES,
    )
    config.FALL_DETECTOR = plans.FALL_MODE_NAMES[start_fall]
    fall_alarm = falls.FallAlarm(config)
    was_falling = False
    battery_monitor = battery.BatteryMonitor(
        config.BATTERY_LOW_PERCENT, config.BATTERY_CRITICAL_PERCENT, config.BATTERY_WARN_REPEAT_MS,
        config.BATTERY_CRITICAL_REPEAT_MS, config.BATTERY_SMOOTHING_MS)
    battery_next_check = time.ticks_ms()

    engine = plans.PlanEngine(
        motor_names=list(config.MOTORS),
        strengths=config.STRENGTHS,
        steer_mode=start_steer,
        stop_button=start_stop,
        both_back_estop=start_back_estop,
        speed_mode=start_speed,
        fall_mode=start_fall,
        idle_pulse_enabled=config.IDLE_PULSE_ENABLED,
        idle_pulse_strength=config.IDLE_PULSE_STRENGTH,
        idle_pulse_on_ms=config.IDLE_PULSE_ON_MS,
        idle_pulse_period_ms=config.IDLE_PULSE_PERIOD_MS,
        stop_pulse_on_ms=config.STOP_PULSE_ON_MS,
        stop_pulse_period_ms=config.STOP_PULSE_PERIOD_MS,
        stop_hold_ms=config.STOP_HOLD_MS,
        emergency_hold_ms=config.EMERGENCY_HOLD_MS,
        disconnect_buzz_ms=config.DISCONNECT_BUZZ_MS,
        joystick_fault_ms=config.JOYSTICK_FAULT_MS,
        double_tap_ms=config.DOUBLE_TAP_MS,
        sweep_step_ms=config.SWEEP_STEP_MS,
        sleep_timeout_ms=config.SLEEP_TIMEOUT_MS,
        sleep_prompt_ms=config.SLEEP_PROMPT_MS,
        setup_timeout_ms=config.SETUP_TIMEOUT_MS,
        steer_min_strength=config.STEER_MIN_STRENGTH,
        rabbit_tap_on_ms=config.RABBIT_TAP_ON_MS,
        rabbit_gap_ms=config.RABBIT_GAP_MS,
        rabbit_pause_min_ms=config.RABBIT_PAUSE_MIN_MS,
        rabbit_pause_max_ms=config.RABBIT_PAUSE_MAX_MS,
        swipe_lead_ms=config.SWIPE_LEAD_MS,
        swipe_soa_ms=config.SWIPE_SOA_MS,
        swipe_land_ms=config.SWIPE_LAND_MS,
        swipe_rest_min_ms=config.SWIPE_REST_MIN_MS,
        swipe_rest_max_ms=config.SWIPE_REST_MAX_MS,
        dyn_pan_period_ms=config.DYN_PAN_PERIOD_MS,
        dyn_pan_ramp_ms=config.DYN_PAN_RAMP_MS,
        speed_ramp_step_ms=config.SPEED_RAMP_STEP_MS,
        speed_ramp_rest_ms=config.SPEED_RAMP_REST_MS,
        speed_hilo_hold_ms=config.SPEED_HILO_HOLD_MS,
    )

    pause_ms = 1000 // config.UPDATES_PER_SECOND
    boot_ms = time.ticks_ms()
    screen_on = True
    screen_off_at = time.ticks_add(boot_ms, config.SCREEN_TIMEOUT_MS)
    device.set_screen_awake(True)

    all_off = {name: 0 for name in config.MOTORS}
    btn_b_down_ms = None
    btn_b_long_fired = False
    was_connected = False
    was_link_lost = False
    sleep_resend_at = None   # while asleep, keep telling skier so a reconnect stays asleep
    wake_pending = False     # retry WAKE_COMMAND once until BLE accepts it on guide wake

    try:
        while True:
            if wdt is not None:
                wdt.feed()
            now = time.ticks_ms()
            link.poll()
            speaker.poll(now)
            x, y, click, btn_top, btn_bottom, btn_a, btn_b, joystick_ok = controller.read()

            # Side button B (protected inside the case):
            #   - Short press (normal mode): enter 3-Step spoken+visual Setup Mode (unless SETUP_LOCKED)
            #   - Hold > 1.5 s (normal mode): simulate lost BLE link
            #   - Inside Setup Mode: short press advances Step 1 -> Step 2 -> Step 3 -> Save & Exit
            fake_disconnect = False
            btn_b_short_release = False
            if btn_b:
                if not screen_on:
                    screen_on = True
                    device.set_screen_awake(True)
                screen_off_at = time.ticks_add(now, config.SCREEN_TIMEOUT_MS)
                if btn_b_down_ms is None:
                    btn_b_down_ms = now
                    btn_b_long_fired = False
                elif engine.setup_step == 0 and time.ticks_diff(now, btn_b_down_ms) >= config.LONG_PRESS_MS:
                    btn_b_long_fired = True
                    fake_disconnect = True
            else:
                if btn_b_down_ms is not None and not btn_b_long_fired:
                    btn_b_short_release = True
                btn_b_down_ms = None
                btn_b_long_fired = False

            # Single short press of Side B enters 5-Step Setup Mode (spoken + visual)
            if engine.setup_step == 0 and btn_b_short_release and not config.SETUP_LOCKED:
                engine.enter_setup(now)
                screen_on = True
                device.set_screen_awake(True)
                speaker.play_voice(
                    ["setup_steer", "steer_{}".format(engine.setup_steer_draft)],
                    now,
                    fallback_beeps=engine.setup_steer_draft,
                )
                link.update(all_off)
                display.show_setup(
                    engine.setup_step,
                    engine.setup_steer_draft,
                    engine.setup_stop_draft,
                    engine.setup_back_estop_draft,
                    engine.setup_speed_draft,
                    engine.setup_fall_draft,
                )
                time.sleep_ms(pause_ms)
                continue

            # Inside 5-Step Setup Mode: keep motors OFF, speak & draw every choice
            if engine.setup_step > 0:
                screen_off_at = time.ticks_add(now, config.SCREEN_TIMEOUT_MS)
                action, d_steer, d_stop, d_bk, d_spd, d_fall = engine.step_setup(now, x, y, btn_a, btn_b_short_release)
                if action == "changed":
                    if engine.setup_step == 1:
                        speaker.play_voice(["steer_{}".format(d_steer)], now, fallback_beeps=d_steer)
                    elif engine.setup_step == 2:
                        speaker.play_voice(["stop_{}".format(d_stop)], now, fallback_beeps=d_stop)
                    elif engine.setup_step == 3:
                        speaker.play_voice(["back_estop_{}".format(d_bk)], now, fallback_beeps=d_bk)
                    elif engine.setup_step == 4:
                        speaker.play_voice(["speed_{}".format(d_spd)], now, fallback_beeps=d_spd)
                    else:
                        speaker.play_voice(["fall_{}".format(d_fall)], now, fallback_beeps=d_fall)
                elif action == "step":
                    if engine.setup_step == 1:
                        speaker.play_voice(["setup_steer", "steer_{}".format(d_steer)], now, fallback_beeps=d_steer)
                    elif engine.setup_step == 2:
                        speaker.play_voice(["setup_stop", "stop_{}".format(d_stop)], now, fallback_beeps=d_stop)
                    elif engine.setup_step == 3:
                        speaker.play_voice(["setup_back_estop", "back_estop_{}".format(d_bk)], now, fallback_beeps=d_bk)
                    elif engine.setup_step == 4:
                        speaker.play_voice(["setup_speed", "speed_{}".format(d_spd)], now, fallback_beeps=d_spd)
                    else:
                        speaker.play_voice(["setup_fall", "fall_{}".format(d_fall)], now, fallback_beeps=d_fall)
                elif action == "saved":
                    device.save_settings(d_steer, d_stop, d_bk, d_spd, d_fall)
                    config.FALL_DETECTOR = plans.FALL_MODE_NAMES[d_fall]
                    fall_alarm = falls.FallAlarm(config)
                    was_falling = False
                    speaker.play_voice(["saved"], now, fallback_beeps=-1)
                elif action == "timeout":
                    speaker.play_voice(["cancelled"], now, fallback_beeps=0)

                link.update(all_off)
                if engine.setup_step > 0:
                    display.show_setup(engine.setup_step, d_steer, d_stop, d_bk, d_spd, d_fall)
                time.sleep_ms(pause_ms)
                continue

            # Handle skier-initiated BLE notifications (BOOT long-press Sleep/Wake on VibraForge)
            for evt in link.pop_events():
                if evt == device.SKIER_EVT_SLEEP:
                    if engine.set_remote_sleep(True, now):
                        sleep_resend_at = time.ticks_add(now, config.SLEEP_RESEND_MS)
                        wake_pending = False
                        speaker.play_sleep_chime(now)
                        if screen_on and not config.SCREEN_ALWAYS_ON:
                            screen_on = False
                            device.set_screen_awake(False)
                elif evt == device.SKIER_EVT_WAKE:
                    if engine.set_remote_sleep(False, now):
                        sleep_resend_at = None
                        wake_pending = False
                        speaker.play_wake_tick(now)

            connected = link.is_connected and not fake_disconnect

            # Audio chime when BLE connects so the guide knows it's live without seeing the screen
            if connected and not was_connected and not engine.sleeping:
                speaker.play_connected_chime(now)
            was_connected = connected

            motor_strengths, active_names, just_slept, just_woke = engine.step(
                now_ms=now,
                x=x,
                y=y,
                click=click,
                btn_top=btn_top,
                btn_bottom=btn_bottom,
                connected=connected,
                btn_a=btn_a,
                joystick_ok=joystick_ok,
            )

            # Opt-in fall detection (config.FALL_DETECTOR != "off"): all motors strong + warble.
            # Never overrides LINK LOST / NO LINK / SLEEP, and a missing IMU reading is ignored.
            falling = False
            if config.FALL_DETECTOR != "off" and not engine.sleeping:
                motion = device.read_motion()
                if motion is not None:
                    falling = fall_alarm.update(motion[0], motion[1], now)
            if falling and connected and not engine.sleeping and active_names != ["LINK LOST!"]:
                motor_strengths = {name: config.STRENGTHS["strong"] for name in motor_strengths}
                active_names = ["FALL"]
                if not was_falling:
                    speaker.play_fall_alarm(now)
            was_falling = falling

            # Low-battery warning (guide StickS3 < 20% / < 10%):
            # Plays 3 descending tones + spoken "Battery low." on guide AND buzzes skier left_arm
            # strong -> medium -> weak 3x over when idle and connected.
            if config.BATTERY_WARN_ENABLED and time.ticks_diff(now, battery_next_check) >= 0:
                battery_next_check = time.ticks_add(now, config.BATTERY_CHECK_MS)
                reading = device.read_battery()
                if reading is not None and battery_monitor.update(now, reading[0], reading[1]):
                    if not speaker.is_busy() and active_names == ["READY"] and not engine.sleeping:
                        speaker.play_low_battery(now)
                        if connected:
                            engine.trigger_low_battery_haptic(now)

            # Fire 2-second guide speaker siren on the leading edge of LINK LOST!,
            # and replay it whenever the guide presses/moves a control while still disconnected.
            is_link_lost = (active_names == ["LINK LOST!"])
            if (is_link_lost and not was_link_lost) or engine.disconnected_input_alert:
                speaker.play_disconnect_alarm(now)
            was_link_lost = is_link_lost

            # Fire loud 2-second emergency siren on sustained (>= 300 ms) joystick I2C fault too
            if engine.joystick_fault_just_started:
                speaker.play_disconnect_alarm(now)

            # Connection check audio response
            if engine.last_check_result == "ok":
                speaker.play_connected_chime(now)
            elif engine.last_check_result == "no_link":
                speaker.play_no_link_bonk(now)

            # Inquisitive chime after 3 min idle suggesting opt-in sleep
            if engine.sleep_prompt_just_started:
                speaker.play_sleep_prompt_chime(now)

            if just_slept:
                sleep_resend_at = now
                wake_pending = False
                speaker.play_sleep_chime(now)
                if screen_on and not config.SCREEN_ALWAYS_ON:
                    screen_on = False
                    device.set_screen_awake(False)
            else:
                if just_woke:
                    wake_pending = True
                    if not engine.disconnected_input_alert:
                        speaker.play_wake_tick(now)
                if not engine.sleeping:
                    if wake_pending and link.send_wake():
                        wake_pending = False
                    link.update(motor_strengths)

            # Guide-initiated sleep: the skier MUST be told (it plays the sleep cue and stops its
            # link-loss alarm). Retry until the write is accepted, then repeat as a safety net -
            # the skier ignores repeats, and a reconnect would otherwise leave it awake.
            if engine.sleeping and sleep_resend_at is not None:
                if time.ticks_diff(now, sleep_resend_at) >= 0 and link.send_sleep():
                    sleep_resend_at = time.ticks_add(now, config.SLEEP_RESEND_MS)
            elif not engine.sleeping:
                sleep_resend_at = None

            # Auto-power-off screen after SCREEN_TIMEOUT_MS (unless SCREEN_ALWAYS_ON is True)
            if screen_on and not config.SCREEN_ALWAYS_ON and time.ticks_diff(now, screen_off_at) >= 0:
                screen_on = False
                device.set_screen_awake(False)

            # Only spend SPI/CPU cycles drawing when the screen is actually powered on
            if screen_on:
                display.update(
                    motor_strengths,
                    active_names,
                    connected,
                    steer_mode=engine.steer_mode,
                    stop_button=engine.stop_button,
                    both_back_estop=engine.both_back_estop,
                    sleeping=engine.sleeping,
                )

            # Keep fast polling while awake or audio is playing so taps/speech stay crisp
            loop_wait = pause_ms if (not engine.sleeping or speaker.is_busy()) else config.SLEEP_POLL_MS
            time.sleep_ms(loop_wait)
    except Exception as e:
        # Leave KeyboardInterrupt uncaught so mpremote can still interrupt into REPL.
        sys.print_exception(e)
        link.send_all_off()
        time.sleep_ms(120)
        device.reset_device()


run()
