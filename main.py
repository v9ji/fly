from pathlib import Path
import time

import cv2
from actions.controls import decide, move
from brain.network import Brain
from perception.capture import get_window
from perception.capture import gameplay_check
import yaml

from perception.capture import get_frame
from perception.looming import crop, motion, split, outward_motion

CONFIG_PATH = Path(__file__).parent / "config" / "minecraft.yaml"

def load_config(path):
    with open(path) as file:
        config = yaml.safe_load(file)
    return config

def main():
    config = load_config(CONFIG_PATH)

    title = config["window"]["title_contains"]
    window = get_window(title)

    if window is None:
        print(f"No window found with title containing '{title}'")
        return

    prev = None
    was_playing = False
    brain = Brain()

    while True:
        is_gameplay = gameplay_check(window)
        
        if not is_gameplay:
            prev = None
            was_playing = False
            time.sleep(0.2)
            continue

        if not was_playing:
            was_playing = True
            print("in game")
        
        time.sleep(1 / config["capture"]["fps"])

        frame = get_frame(window)

        # cropping stuff
        height, width = frame.shape
        new_width = config["capture"]["resize_width"]
        new_height = int(height * new_width / width)

        frame = cv2.resize(frame, (new_width, new_height))
        frame = crop(frame, config["perception"]["roi_top"], config["perception"]["roi_bottom"])

        # detecting motion
        if prev is None:
            prev = frame
            continue
        else:
            flow = motion(prev, frame)
            prev = frame
            left, right = split(flow)
            
            l = outward_motion(left)
            r = outward_motion(right)
            print(l, r)
            
            fired = brain.step(l, r)
            print(fired)

            key = decide(fired)
            if key is not None:
                print(key)
                if config["controls"]["press_keys"]:
                    move(key, config["controls"]["hold_seconds"])
                    prev = None
                    brain = Brain()
            

if __name__ == "__main__":
    main()