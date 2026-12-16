import math
import unittest
import numpy as np
from modules.state import Experience
from test_resize_fix import open_pair, advance


def oriented(degrees, distance=180):
    hands=open_pair(65)
    v=np.array([math.cos(math.radians(degrees)),math.sin(math.radians(degrees))])*distance/2
    for h,p in zip(hands,[np.array([320,180])-v,np.array([320,180])+v]):
        h.points[:,:2]+=p-h.palm
    return hands

class SpreadRotation(unittest.TestCase):
    def start(self):
        e=Experience(aspect=1.); e.viewport=(640,360); e.state='MAGIC'
        advance(e,oriented(0),25); self.assertEqual(e.state,'ACTIVE'); return e
    def test_tilt_both_directions_and_same_size(self):
        e=self.start(); width=e.portal.width
        for angle in (45,-45,0):
            advance(e,oriented(angle),25)
            self.assertAlmostEqual(math.degrees(e.portal.angle),angle,places=3)
            self.assertAlmostEqual(e.portal.width,width,places=3)
    def test_swap_and_loss_dont_flip(self):
        e=self.start(); advance(e,oriented(40),25)
        advance(e,[],20); advance(e,oriented(40)[::-1],25)
        self.assertAlmostEqual(math.degrees(e.portal.angle),40,places=3)
    def test_continuous_turn(self):
        e=self.start()
        for angle in range(0,361,20):
            advance(e,oriented(angle),20)
        self.assertAlmostEqual(math.degrees(e.portal.angle),360,places=2)
    def test_fullscreen_straightens_and_recovers(self):
        e=self.start(); advance(e,oriented(20,510),30)
        self.assertEqual(e.full_mix,1.)
        self.assertEqual(e.display_portal(640,360).angle,0.)
        advance(e,oriented(35),30)
        self.assertEqual(e.full_mix,0.)
        self.assertAlmostEqual(math.degrees(e.display_portal(640,360).angle),35,places=3)
