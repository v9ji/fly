import mss
import numpy as np
import cv2
import pygetwindow as gw
import win32gui

sct = mss.MSS()

def get_window(title):
    windows = gw.getWindowsWithTitle(title)

    if windows:
        return windows[0]
    return None

def get_frame(window):
    region = {
        "top": window.top,
        "left": window.left,
        "height": window.height,
        "width": window.width
    }

    screenshot = np.array(sct.grab(region))
    frame = cv2.cvtColor(screenshot, cv2.COLOR_BGRA2GRAY)

    return frame