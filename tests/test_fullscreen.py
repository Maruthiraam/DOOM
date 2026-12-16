import unittest
import numpy as np
from doom_cinematic import crop_to_screen

class FullscreenTests(unittest.TestCase):
    def test_wide_monitor_crops_height(self):
        frame = np.zeros((480, 640, 3), np.uint8)
        frame[60:420] = 55
        out = crop_to_screen(frame, 1920, 1080)
        self.assertEqual(out.shape, (360, 640, 3))
        self.assertTrue(np.all(out == 55))

    def test_narrow_monitor_crops_width(self):
        frame = np.zeros((720, 1280, 3), np.uint8)
        frame[:, 160:1120] = 55
        out = crop_to_screen(frame, 1024, 768)
        self.assertEqual(out.shape, (720, 960, 3))
        self.assertTrue(np.all(out == 55))

    def test_matching_ratio_no_crop(self):
        frame = np.full((540, 960, 3), 77, np.uint8)
        np.testing.assert_array_equal(crop_to_screen(frame, 1920, 1080), frame)
