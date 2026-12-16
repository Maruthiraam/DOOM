import unittest
import numpy as np
from modules.effects import Effects
from modules.state import Experience
from modules.scene import Scene
from test_resize_fix import open_pair, advance

class SheetTests(unittest.TestCase):
    def test_no_frame_no_colour_change(self):
        e=Experience(); e.manual(640,360); fx=Effects('low')
        src=np.full((80,80,3),(22,55,88),np.uint8)
        frame=np.full((360,640,3),12,np.uint8); layer=np.zeros_like(frame)
        fx.portal(frame,layer,e.portal,src,1.,1.)
        self.assertFalse(layer.any()); np.testing.assert_array_equal(frame[180,320],src[40,40]); self.assertTrue((frame[0,0]==12).all())
        self.assertEqual(fx.c1,fx.e1)
    def test_open_palms_center_sheet(self):
        e=Experience(aspect=1.); e.state="MAGIC"; hands=open_pair(100); advance(e,hands)
        a,b=[h.palm for h in hands]; self.assertAlmostEqual(e.portal.width,.72*np.linalg.norm(b-a)); np.testing.assert_allclose(e.portal.center,(a+b)/2)
    def test_magic_remains_with_movie(self):
        e=Experience(); e.manual(640,360); e.circle_fade=1.; fx=Effects('low'); s=Scene()
        try:
            from unittest.mock import patch
            with patch.object(fx, "circle", wraps=fx.circle) as circles, patch.object(fx, "arcs", wraps=fx.arcs) as arcs:
                for i in range(10):
                    out=fx.render(np.zeros((360,640,3),np.uint8),open_pair(100),e,s,i/30,.033,False)
                self.assertEqual(circles.call_count,20)
                self.assertEqual(arcs.call_count,0)
            self.assertTrue(fx.particles)
        finally: s.close()
