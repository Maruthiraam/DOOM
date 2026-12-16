"""Non-geometric enhancement for the detector only. Never changes display pixels."""
import cv2
import numpy as np


class LowLightEnhancer:
    def __init__(self):
        self.clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        self.strength = None
        self.level = 0.

    def apply(self, frame, dt=1/30):
        # Use a small luminance sample to keep the normal-light path inexpensive.
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        sample = gray[::4, ::4]
        self.level = float(np.percentile(sample, 75))
        mean = float(sample.mean())
        # A bright background should not completely suppress enhancement of dark hands.
        target = float(np.clip((110. - min(self.level, mean * 1.5)) / 80., 0., 1.))
        if self.strength is None:
            self.strength = target
        else:
            self.strength += (target - self.strength) * (1 - np.exp(-max(dt, .001)/.18))
        strength = float(self.strength)
        if strength < .025 or not np.any(sample):
            return frame
        ycc = cv2.cvtColor(frame, cv2.COLOR_BGR2YCrCb)
        y = ycc[:, :, 0]
        # Mild luminance-only denoising reduces amplified sensor grain.
        if strength > .45:
            y = cv2.bilateralFilter(y, 5, 20, 3)
        gamma = 1. - .52 * strength
        lut = np.rint(255 * (np.arange(256, dtype=np.float32)/255.)**gamma).astype(np.uint8)
        lifted = cv2.LUT(y, lut)
        local = self.clahe.apply(lifted)
        ycc[:, :, 0] = cv2.addWeighted(lifted, 1-.35*strength, local, .35*strength, 0)
        return cv2.cvtColor(ycc, cv2.COLOR_YCrCb2BGR)
