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

def gameplay_check(window):
    active_window = gw.getActiveWindow()
    # this flag is for the mouse, if mouse is visible, then it's not in game
    flag = win32gui.GetCursorInfo()[0] == 0

    if not active_window:
        return False

    if window.title != active_window.title:
        return False
    return flag