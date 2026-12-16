import unittest
from unittest.mock import patch
import numpy as np
from modules.state import Experience
from modules.effects import Effects
from test_resize_fix import open_pair, advance, pinch_pair
from test_core import hand, lpair

class SolidScene:
    def frame(self,t): return np.full((80,80,3),(22,55,88),np.uint8)

class FullSpread(unittest.TestCase):
    def start(self):
        e=Experience(aspect=1.); e.viewport=(640,360); e.state='MAGIC'; advance(e,open_pair(65),25); self.assertEqual(e.state,'ACTIVE'); return e
    def test_fullscreen_and_return(self):
        e=self.start(); advance(e,open_pair(250),30); self.assertEqual(e.full_mix,1.)
        p=e.display_portal(640,360); self.assertGreaterEqual(p.width,640); self.assertGreaterEqual(p.height,360); self.assertEqual(p.angle,0.)
        advance(e,open_pair(65),30); self.assertEqual(e.full_mix,0.); self.assertLess(e.portal.width,640)
    def test_fullscreen_pixels_and_no_overlays(self):
        e=self.start(); advance(e,open_pair(250),30); fx=Effects('low'); s=SolidScene()
        with patch.object(fx,'circle',wraps=fx.circle) as circles:
            out=fx.render(np.zeros((360,640,3),np.uint8),open_pair(250),e,s,1,.033,True)
            self.assertEqual(circles.call_count,0); self.assertTrue((out==[22,55,88]).all())
            advance(e,open_pair(65),30); out=fx.render(np.zeros_like(out),open_pair(65),e,s,2,.033,False); self.assertEqual(circles.call_count,2)
    def test_fullscreen_freeze_reacquire_shrink(self):
        e=self.start(); advance(e,open_pair(250),30); advance(e,[],30); self.assertEqual(e.full_mix,1.); self.assertEqual(e.state,'LOCKED')
        advance(e,open_pair(200),20); self.assertGreater(e.full_mix,0.); self.assertLess(e.full_mix,1.); advance(e,open_pair(65),30); self.assertEqual(e.full_mix,0.)
    def test_fullscreen_fists_close(self):
        e=self.start(); advance(e,open_pair(250),30); advance(e,[hand([150,150],kind='fist'),hand([450,250],kind='fist')],80); self.assertIsNone(e.portal); self.assertEqual(e.full_mix,0.)
    def test_pinch_does_not_summon(self):
        e=Experience(); advance(e,pinch_pair(150),30); self.assertIsNone(e.portal)
        e.state='MAGIC'; advance(e,pinch_pair(150),30); self.assertIsNone(e.portal)
