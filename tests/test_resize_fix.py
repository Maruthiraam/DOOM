import unittest
import numpy as np
from test_core import hand, lpair
from modules.state import Experience
from modules.gestures import rectangle


def open_pair(d):
    hands = [hand([300-d,220-d*.6]), hand([300+d,220+d*.6])]
    for h in hands:
        for i in (9,13,17):
            x,y,z=h.points[i]
            h.points[i+1:i+4]=[[x,y-20,z],[x,y-40,z],[x,y-60,z]]
    return hands


def advance(e,hands,n=15):
    for _ in range(n): e.update(hands,.04)


def pinch_pair(d, center=(300,220)):
    return [hand([center[0]-d,center[1]],kind='pinch'),hand([center[0]+d,center[1]],kind='pinch')]

class ResizeFix(unittest.TestCase):
    def test_spread_resize(self):
        e=Experience(); e.state='MAGIC'; advance(e,open_pair(45)); self.assertEqual(e.state,'ACTIVE'); base=e.portal.width
        advance(e,open_pair(180)); self.assertGreater(e.portal.width,base*3.8)
        advance(e,open_pair(65)); self.assertLess(e.portal.width,base*1.6)
        self.assertEqual(e.reveal,1.)
    def test_manual_regrab_uses_current_spacing(self):
        e=Experience(); e.manual(960,540)
        advance(e,open_pair(100)); self.assertEqual(e.state,'ACTIVE')
        small=e.portal.width
        advance(e,open_pair(150)); self.assertGreater(e.portal.width,small)
        e.update([], .04); frozen=e.portal.width
        advance(e,[],20); self.assertEqual(e.portal.width,frozen)
        advance(e,open_pair(75)); self.assertLess(e.portal.width,frozen)
        medium=e.portal.width
        advance(e,open_pair(50)); self.assertLess(e.portal.width,medium)
    def test_release_one_hand_freezes(self):
        e=Experience(); advance(e,lpair(100)); width=e.portal.width
        advance(e,open_pair(170)[:1]); self.assertEqual(e.state,'LOCKED'); self.assertEqual(e.portal.width,width)
