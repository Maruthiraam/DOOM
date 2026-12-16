import unittest
import numpy as np
from modules.state import Experience
from modules.scene import Scene
from modules.effects import Effects
from test_core import hand, lpair
from test_resize_fix import open_pair, advance, pinch_pair

class DoomVisibility(unittest.TestCase):
    def test_no_accidental_scene_change(self):
        e=Experience()
        e.manual(640,360)
        for _ in range(40):
            e.update([hand([200,200],kind='fist')], .04)
            self.assertFalse(any(ev[0]=='SCENE' for ev in e.events))
    def test_open_without_expansion(self):
        e=Experience(); e.state='MAGIC'
        advance(e,lpair(),40)
        self.assertEqual(e.state,'ACTIVE')
        self.assertEqual(e.reveal,1.)
    def test_double_pinch_no_summon(self):
        e=Experience(); e.state='MAGIC'
        advance(e,pinch_pair(160),50)
        self.assertEqual(e.state,'MAGIC')
        self.assertIsNone(e.portal)
    def test_tracking_loss_during_opening(self):
        e=Experience(); e.state='MAGIC'; advance(e,lpair(),6)
        advance(e,[],30)
        self.assertEqual(e.state,'LOCKED')
        self.assertEqual(e.reveal,1.)
    def test_movie_visible(self):
        s=Scene()
        try:
            e=Experience(aspect=s.aspect); e.manual(640,360)
            out=Effects('low').render(np.zeros((360,640,3),np.uint8),[],e,s,0,.033,False)
            self.assertGreater(out[120:240,260:380].mean(),5)
            self.assertIsNotNone(s.video)
        finally: s.close()
