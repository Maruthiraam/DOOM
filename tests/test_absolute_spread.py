import unittest
import numpy as np
from modules.state import Experience
from modules.effects import Effects
from test_core import hand
from test_resize_fix import open_pair, advance
from test_full_spread import SolidScene
from unittest.mock import patch

class AbsoluteSpread(unittest.TestCase):
    def test_wrist_cross_then_small_sheet_then_fullscreen(self):
        e=Experience(aspect=1.); e.viewport=(640,360)
        cross=[hand([200,200],-.6),hand([245,200],.6)]
        advance(e,cross,10); self.assertEqual(e.state,'MAGIC'); self.assertIsNone(e.portal)
        fx=Effects('low')
        with patch.object(fx,'circle',wraps=fx.circle) as draw:
            fx.render(np.zeros((360,640,3),np.uint8),cross,e,SolidScene(),0,.033,False)
            self.assertEqual(draw.call_count,2)
        advance(e,open_pair(30),25); self.assertEqual(e.state,'ACTIVE')
        self.assertLess(e.portal.width,640*.20)
        small=e.portal.width
        advance(e,open_pair(120),25); self.assertGreater(e.portal.width,small*1.4)
        advance(e,open_pair(250),25); self.assertEqual(e.full_mix,1.)
        advance(e,open_pair(30),30); self.assertEqual(e.full_mix,0.)
        self.assertAlmostEqual(e.portal.width,small,places=3)
    def test_absolute_spacing_independent_of_initial_size(self):
        a=Experience(aspect=1.); b=Experience(aspect=1.)
        for e,d in ((a,30),(b,180)):
            e.viewport=(640,360); e.state='MAGIC'; advance(e,open_pair(d),25)
            advance(e,open_pair(90),30)
        self.assertAlmostEqual(a.portal.width,b.portal.width,places=3)
    def test_closer_than_initial_still_shrinks(self):
        e=Experience(aspect=1.); e.viewport=(640,360); e.state='MAGIC'
        advance(e,open_pair(140),25); large=e.portal.width
        advance(e,open_pair(8),30)
        self.assertLess(e.portal.width,large*.6); self.assertGreater(e.circle_fade,.99)
        self.assertGreaterEqual(e.portal.width,640*.18-1e-4)
