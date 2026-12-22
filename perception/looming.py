import numpy as np
import cv2

def motion(prev, curr):
    flow = cv2.calcOpticalFlowFarneback(prev, curr, None, 0.5, 3, 15, 3, 5, 1.2, 0)
    return flow

def crop(frame, roi_top, roi_bottom):
    height = frame.shape[0]

    crop_top = int(height * roi_top)
    crop_bottom = int(height * roi_bottom)

    return frame[crop_top:crop_bottom, :]

def split(flow):
    width = flow.shape[1]
    mid = width // 2

    left = flow[:, :mid]
    right = flow[:, mid:]
    
    return left, right

def outward_motion(side):
    height, width, *_ = side.shape
    cx = width / 2
    cy = height / 2
    
    ys, xs = np.indices((height, width))
    dx = xs - cx
    dy = ys - cy

    spoke_lengths = np.hypot(dx, dy) + 1e-6
    ux = dx / spoke_lengths
    uy = dy / spoke_lengths

    dot_products = side[..., 0] * ux + side[..., 1] * uy
    return np.mean(dot_products)