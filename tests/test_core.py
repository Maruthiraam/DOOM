import unittest
import numpy as np
from modules.gestures import Hand, crossed, rectangle
from modules.portal import Portal, Manipulator,initial
from modules.state import Experience
from modules.scene import Scene
from modules.effects import Effects

# Synthetic landmarks in pixel coordinates: straight index, extended thumb, curled other fingers.
def hand(center,rotation=0,kind='L'):
    p=np.array([[0,40],[-16,20],[-22,5],[-42,5],[-62,5],[-10,0],[-10,-22],[-10,-42],[-10,-62],[0,0],[0,-15],[0,-5],[0,6],[12,0],[12,-13],[12,-4],[12,8],[24,4],[24,-9],[24,0],[24,10]],float)
    if kind=='pinch': p[4]=p[8]+[2,0]
    if kind=='fist': p[6:9]=[[-10,-15],[-10,-5],[-10,6]]; p[4]=[-12,8]
    c,s=np.cos(rotation),np.sin(rotation); p=p@np.array([[c,s],[-s,c]])+center
    return Hand(np.column_stack((p,np.zeros(21))))

def lpair(d=100): return [hand([300-d,220-d*.6],np.pi),hand([300+d,220+d*.6])]

class Tests(unittest.TestCase):
    def test_scale_translate_rotate(self):
        a=np.array([100.,100]); b=np.array([300.,200]); portal=initial(a,b); m=Manipulator(portal,a,b)
        target=m.target(a*2+10,b*2+10); self.assertAlmostEqual(target.width,portal.width*2); np.testing.assert_allclose(target.center,portal.center*2+10)
        mid=(a+b)/2; v=b-a; v=np.array([-v[1],v[0]]); t=m.target(mid-v/2,mid+v/2); self.assertAlmostEqual(t.angle,np.pi/2)
    def test_aspect_and_corners(self):
        p=Portal(np.array([300.,200.]),160,100,.7); c=p.corners(); self.assertAlmostEqual(np.linalg.norm(c[0]-c[1]),160,places=3); self.assertAlmostEqual(np.linalg.norm(c[1]-c[2]),100,places=3)
    def test_gestures(self):
        self.assertTrue(rectangle(lpair())); self.assertFalse(rectangle([hand([100,100]),hand([400,300])]))
        self.assertTrue(hand([100,100],kind='pinch').pinch); self.assertTrue(hand([100,100],kind='fist').fist)
        self.assertTrue(crossed([hand([200,200],-.6),hand([245,200],.6)])); self.assertFalse(crossed(lpair()))
    def test_state_flow(self):
        e=Experience(); cross=[hand([200,200],-.6),hand([245,200],.6)]
        for _ in range(10): e.update(cross,.04)
        self.assertEqual(e.state,'MAGIC')
        for _ in range(10): e.update(lpair(),.04)
        self.assertIn(e.state,('ACTIVE','OPENING')); base=e.portal.width
        for _ in range(15): e.update(lpair(145),.04)
        self.assertEqual(e.state,'ACTIVE'); self.assertGreater(e.portal.width,base*1.3)
        for _ in range(15): e.update(lpair(80),.04)
        self.assertLess(e.portal.width,base*.9); self.assertEqual(e.reveal,1)
        for _ in range(10): e.update([],.04)
        self.assertEqual(e.state,'LOCKED'); width=e.portal.width
        for _ in range(10): e.update([],.04)
        self.assertEqual(e.portal.width,width)
        pin=[hand([150,150]),hand([450,250])]
        for _ in range(10): e.update(pin,.04)
        self.assertEqual(e.state,'ACTIVE'); self.assertAlmostEqual(e.portal.width,width,places=3)
        fists=[hand([150,150],kind='fist'),hand([450,250],kind='fist')]
        for _ in range(80): e.update(fists,.04)
        self.assertEqual(e.state,'IDLE')
    def test_cinematic_asset_aspect(self):
        from config import ASSETS
        import cv2
        source=cv2.imread(str(ASSETS/"doom_throne.png"))
        self.assertIsNotNone(source)
        scene=Scene(); self.assertAlmostEqual(scene.aspect,source.shape[1]/source.shape[0],places=3)
        exp=Experience(aspect=scene.aspect); exp.manual(640,360)
        self.assertAlmostEqual(exp.portal.width/exp.portal.height,scene.aspect)
        self.assertEqual(scene.frame(1).shape,scene.image.shape); scene.close()
    def test_movie_loop(self):
        scene=Scene()
        try:
            self.assertIsNotNone(scene.video)
            self.assertEqual(scene.count,192)
            first=scene.frame(0).copy()
            for i in range(1,97): later=scene.frame(i/24).copy()
            self.assertGreater(np.mean(np.abs(first.astype(float)-later.astype(float))),1.)
            for i in range(97,193): final=scene.frame(i/24).copy()
            self.assertEqual(scene.index,0)
            np.testing.assert_array_equal(first,final)
        finally: scene.close()
    def test_render(self):
        scene=Scene(); exp=Experience(); exp.manual(640,360); effects=Effects('low'); frame=np.zeros((360,640,3),np.uint8)
        result=effects.render(frame,lpair(),exp,scene,1.,.033)
        self.assertEqual(result.shape,frame.shape); self.assertEqual(result.dtype,np.uint8); self.assertGreater(result.max(),100); scene.close()

if __name__=='__main__': unittest.main()
