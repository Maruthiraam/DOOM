import unittest
from unittest.mock import patch
import numpy as np
from modules.state import Experience
from modules.effects import Effects
from test_core import hand, lpair
from test_resize_fix import open_pair, advance

class PersistentCircles(unittest.TestCase):
    def test_cross_to_open_to_locked_and_regrab(self):
        e=Experience()
        advance(e,[hand([200,200],-.6),hand([245,200],.6)],30)
        self.assertEqual(e.state,'MAGIC'); self.assertGreater(e.circle_fade,.99)
        advance(e,open_pair(60),20)
        self.assertEqual(e.state,'ACTIVE'); self.assertGreater(e.circle_fade,.99)
        width=e.portal.width
        advance(e,open_pair(120),20)
        self.assertGreater(e.portal.width,width*1.8); self.assertGreater(e.circle_fade,.99)
        advance(e,[],20)
        self.assertEqual(e.state,'LOCKED'); self.assertGreater(e.circle_fade,.99)
        advance(e,open_pair(100),20)
        self.assertEqual(e.state,'ACTIVE'); self.assertGreater(e.circle_fade,.99)
        advance(e,[hand([150,150],kind='fist'),hand([450,250],kind='fist')],80)
        self.assertEqual(e.state,'IDLE'); self.assertEqual(e.circle_fade,0.)
    def test_direct_frame_and_manual(self):
        e=Experience(); advance(e,lpair(),40)
        self.assertGreater(e.circle_fade,.99)
        e.manual(640,360); self.assertEqual(e.circle_fade,1.)
        e.reset(); self.assertEqual(e.circle_fade,0.)
    def test_render_with_and_without_hands(self):
        class FlatScene:
            def frame(self,t): return np.full((80,80,3),60,np.uint8)
        e=Experience(); e.manual(640,360); fx=Effects('low'); s=FlatScene()
        with patch.object(fx,'circle',wraps=fx.circle) as circles:
            frame=np.zeros((360,640,3),np.uint8)
            fx.render(frame.copy(),open_pair(180),e,s,0,.033,False)
            self.assertEqual(circles.call_count,2)
            fx.render(frame.copy(),[],e,s,.033,.033,False)
            self.assertEqual(circles.call_count,2)
            fx.render(frame.copy(),open_pair(180),e,s,.066,.033,False)
            self.assertEqual(circles.call_count,4)
