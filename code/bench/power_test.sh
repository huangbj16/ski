#!/bin/sh
# Start a power test on the stick with one command, whatever state it's in.
#
#   code/bench/power_test.sh idle          # 3 minutes (TEST_SECONDS in power_test.py)
#   code/bench/power_test.sh radio 120     # 2 minutes
#
# 1. Restarts the stick, which stops anything still running from before and
#    switches battery charging back on.
# 2. Copies the program and the test onto it, so the test runs the current code.
# 3. Starts the test and returns straight away. The test runs on the stick by
#    itself, so you can swap USB cables while it runs.

TEST=${1:-idle}
SECONDS_TO_RUN=$2

case "$TEST" in
    idle|app|radio) ;;
    *) echo "Unknown test '$TEST'. Use: idle, app or radio"; exit 1 ;;
esac

if [ -n "$SECONDS_TO_RUN" ]; then
    START="import power_test; power_test.run('$TEST', $SECONDS_TO_RUN)"
else
    START="import power_test; power_test.run('$TEST')"
fi

cd "$(dirname "$0")/.." || exit 1

find_stick() {
    ls /dev/cu.usbmodem* 2>/dev/null | head -1
}

PORT=$(find_stick)
if [ -z "$PORT" ]; then
    echo "Stick not found. Is it plugged in with a data cable (not the meter one)?"
    exit 1
fi

echo "Restarting the stick..."
# esptool can restart the stick even when it isn't answering commands.
# The watchdog restart is the one that works over the StickS3's USB port.
uvx esptool --port "$PORT" --after watchdog_reset chip_id > /dev/null 2>&1
sleep 6

echo "Copying files and starting '$TEST'..."
for attempt in 1 2 3 4 5; do
    PORT=$(find_stick)    # the port name can change after a restart
    if [ -n "$PORT" ] && uvx mpremote connect "$PORT" resume \
            cp config.py main.py signals.py falls.py device.py screen.py bench/power_test.py :/flash/ + \
            exec --no-follow "$START" > /dev/null 2>&1; then
        echo "Started. Swap cables whenever you like."
        echo "The stick shows a countdown, then 'Done. Charging on.' when finished."
        exit 0
    fi
    sleep 2
done

echo "Couldn't start the test. Unplug and replug the stick, then try again."
exit 1
