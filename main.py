import time
from pathlib import Path

import cv2
import keyboard
import yaml

from actions.controls import decide, move
from brain.network import Brain
from perception.capture import gameplay_check, get_frame, get_window
from perception.looming import crop, motion, outward_motion, split

CONFIG_PATH = Path(__file__).parent / "config" / "minecraft.yaml"

running = False


def load_config(path):
    with open(path) as file:
        config = yaml.safe_load(file)
    return config


def toggle_running():
    global running
    running = not running
    print("running" if running else "paused")


def wait_for_window(title):
    window = get_window(title)
    if window is None:
        print(f"waiting for a window with '{title}' in its title...")
    while window is None:
        time.sleep(2)
        window = get_window(title)
    return window


def shrink(frame, new_width):
    height, width = frame.shape
    new_height = int(height * new_width / width)
    return cv2.resize(frame, (new_width, new_height), interpolation=cv2.INTER_AREA)


def see(window, config):
    """Grab one frame, small and without the sky."""
    frame = shrink(get_frame(window), config["capture"]["resize_width"])
    return crop(frame, config["perception"]["roi_top"], config["perception"]["roi_bottom"])


def main():
    config = load_config(CONFIG_PATH)
    controls = config["controls"]
    frame_time = 1 / config["capture"]["fps"]

    window = wait_for_window(config["window"]["title_contains"])
    print("found:", window.title)

    keyboard.add_hotkey(controls["toggle"], toggle_running)
    print(f"press {controls['toggle']} to start or pause, ctrl+c here to quit")

    brain = Brain()
    prev = None

    try:
        while True:
            start = time.time()

            # paused or in a menu: forget everything and check again soon
            if not running or not gameplay_check(window):
                brain = Brain()
                prev = None
                time.sleep(0.1)
                continue

            frame = see(window, config)

            # the first frame has nothing to compare against
            if prev is None:
                prev = frame
                time.sleep(frame_time)
                continue

            # see: how much is spreading outward on each side
            left, right = split(motion(prev, frame))
            left_loom = outward_motion(left)
            right_loom = outward_motion(right)
            prev = frame

            # think: pour that into the buckets
            fired = brain.step(left_loom, right_loom)
            print(f"left {left_loom:+.3f}  right {right_loom:+.3f}  buckets (right, left) {brain.levels.round(2)}")

            # move: only if something fired
            key = decide(fired)
            if key is not None:
                print("DODGE", key)
                if controls["dodge"]:
                    move(key, controls["dodge_seconds"])
                    # the view just shifted, so start fresh
                    brain = Brain()
                    prev = None

            # sleep for whatever is left of this frame's time
            time.sleep(max(0, frame_time - (time.time() - start)))

    except KeyboardInterrupt:
        print("stopped")


if __name__ == "__main__":
    main()