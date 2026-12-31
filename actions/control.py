import time
import pydirectinput

def decide(fired):
    right, left = fired
    if right and left:
        return "s" # going backwards if motion detected on both sides
    elif right:
        return "a" # moving opposite direction if motion on right
    elif left:
        return "d" # moving opposite direction if motion on left
    else:
        return None

def move(key, seconds):
    pydirectinput.keyDown(key)
    time.sleep(seconds)
    pydirectinput.keyUp(key)