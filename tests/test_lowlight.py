import unittest
from unittest.mock import Mock
from types import SimpleNamespace
import time
import cv2
import numpy as np
from modules.lowlight import LowLightEnhancer
from modules.tracking import Tracker, visual_hands
from test_core import hand


class LowLightTests(unittest.TestCase):
    def test_dark_brightening_and_source_preserved(self):
        x=np.tile(np.arange(10,70,dtype=np.uint8),(80,1))
        frame=cv2.cvtColor(x,cv2.COLOR_GRAY2BGR); original=frame.copy()
        out=LowLightEnhancer().apply(frame)
        self.assertGreater(out.mean(),frame.mean()+15)
        np.testing.assert_array_equal(frame,original)
        self.assertEqual(out.shape,frame.shape); self.assertEqual(out.dtype,np.uint8)

    def test_bright_bypass(self):
        frame=np.full((64,96,3),160,np.uint8)
        np.testing.assert_array_equal(LowLightEnhancer().apply(frame),frame)

    def test_black_not_invented(self):
        frame=np.zeros((64,96,3),np.uint8)
        np.testing.assert_array_equal(LowLightEnhancer().apply(frame),frame)

    def test_hold_is_visual_only_and_expires(self):
        a,b=hand([100,100]),hand([300,100]); prev={'A':(a,1.,np.zeros(2)), 'B':(b,1.,np.zeros(2))}
        self.assertEqual(len(visual_hands({},prev,1.1)),2)
        self.assertEqual(len(visual_hands({'A':a},prev,1.2)),1)
        self.assertEqual(visual_hands({},prev,1.2),[])

    def test_detector_receives_enhanced_frame_not_display_frame(self):
        tracker=Tracker.__new__(Tracker)
        tracker.enhancer=LowLightEnhancer(); tracker.last_ms=-1; tracker.start=time.monotonic()
        a=hand([100,100]); tracker.previous={'A':(a,time.monotonic(),np.zeros(2))}
        tracker.mp=SimpleNamespace(Image=lambda **kw:kw['data'],ImageFormat=SimpleNamespace(SRGB=1))
        tracker.detector=Mock(); tracker.detector.detect_for_video.return_value=SimpleNamespace(hand_landmarks=[],handedness=[])
        frame=np.full((80,100,3),30,np.uint8); original=frame.copy()
        self.assertEqual(tracker.update(frame,.033),[])
        self.assertGreater(tracker.detector.detect_for_video.call_args.args[0].mean(),frame.mean())
        np.testing.assert_array_equal(frame,original)
        self.assertEqual(len(tracker.render_hands),1)

if __name__=='__main__': unittest.main()
