import unittest
import numpy as np
from modules.scene import Scene, MODES
from modules.state import Experience
from modules.effects import Effects
from test_core import hand, lpair
from test_resize_fix import open_pair, advance

class DoomOnly(unittest.TestCase):
    def test_only_throne_available(self):
        self.assertEqual(MODES,['THRONE'])
        s=Scene()
        try:
            self.assertIsNotNone(s.video)
            for name in ('NEGATIVE','HEATMAP','MIRROR','RIFT'):
                with self.assertRaises(ValueError): s.set_mode(name)
            self.assertEqual(s.set_mode(100),'THRONE')
        finally: s.close()
    def test_double_pinch_never_switches(self):
        e=Experience(); e.manual(640,360)
        pins=[hand([150,150],kind='pinch'),hand([450,250],kind='pinch')]
        for hands in (pins,[],pins,open_pair(100),pins):
            for _ in range(40):
                e.update(hands,.04)
                self.assertFalse(any(ev[0]=='SCENE' for ev in e.events))
        self.assertIsNotNone(e.portal)
    def test_direct_frame(self):
        e=Experience(); advance(e,lpair(),40)
        self.assertEqual(e.state,'ACTIVE'); self.assertEqual(e.reveal,1.)
    def test_camera_does_not_replace_movie(self):
        s=Scene()
        try:
            a=s.frame(0,np.zeros((120,160,3),np.uint8)).copy()
            b=s.frame(0,np.full((120,160,3),255,np.uint8)).copy()
            np.testing.assert_array_equal(a,b)
        finally: s.close()
