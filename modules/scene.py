import cv2
import numpy as np
from config import ASSETS


def throne_art(w=960,h=600):
    """Original procedural fan-art illustration; no downloaded media."""
    img=np.zeros((600,960,3),np.uint8)
    yy,xx=np.mgrid[:600,:960]; glow=np.exp(-(((xx-480)/285)**2+((yy-245)/290)**2))
    img[:]=np.stack([8+22*glow,10+54*glow,7+14*glow],axis=-1).astype(np.uint8)
    def poly(pts,c,edge=None):
        p=np.array(pts,np.int32); cv2.fillPoly(img,[p],c,cv2.LINE_AA)
        if edge: cv2.polylines(img,[p],True,edge,2,cv2.LINE_AA)
    def line(a,b,c,t=2): cv2.line(img,a,b,c,t,cv2.LINE_AA)
    # Vaulted hall, columns and floor perspective.
    for x in (70,190,770,890):
        poly([(x-26,0),(x+26,0),(x+20,460),(x-20,460)],(29,38,31),(49,66,52))
        line((x-15,0),(x-10,440),(56,77,60),3); line((x+15,0),(x+10,440),(12,20,14),5)
        cv2.ellipse(img,(x,125),(10,32),0,0,360,(45,191,78),-1,cv2.LINE_AA)
    cv2.ellipse(img,(480,270),(276,252),0,180,360,(47,77,49),12,cv2.LINE_AA)
    cv2.ellipse(img,(480,270),(251,225),0,180,360,(65,106,65),2,cv2.LINE_AA)
    for x in range(-400,1500,125): line((480,400),(x,600),(34,46,34),1)
    for y in (456,478,510,550,596): line((0,y),(960,y),(32,47,33),1)
    # Throne dais and carved throne.
    for y,half in [(535,255),(514,220),(493,183)]:
        poly([(480-half,y),(480+half,y),(480+half+18,y+20),(480-half-18,y+20)],(39,51,43),(83,107,82))
    poly([(315,480),(315,178),(344,96),(384,142),(414,74),(450,120),(480,48),(510,120),(546,74),(576,142),(616,96),(645,178),(645,480)],(39,55,49),(97,123,100))
    poly([(350,431),(350,188),(480,97),(610,188),(610,431)],(20,40,28),(69,113,67))
    for x in (332,628):
        line((x,179),(x,478),(112,131,117),4)
        cv2.circle(img,(x,175),10,(55,183,91),-1,cv2.LINE_AA)
    # Cape silhouette, hood and layered armor.
    poly([(437,214),(378,228),(337,293),(322,458),(276,503),(403,512),(480,462),(561,512),(685,503),(638,458),(623,293),(582,228),(523,214)],(29,75,32),(49,115,53))
    for a,b in [((379,254),(344,480)),((405,257),(390,475)),((581,254),(616,480)),((555,257),(570,475))]: line(a,b,(18,43,20),9)
    poly([(429,231),(480,217),(531,231),(553,287),(530,364),(480,383),(430,364),(407,287)],(103,117,112),(171,185,176))
    poly([(430,246),(480,267),(530,246),(519,302),(480,322),(441,302)],(146,158,150),(190,203,194))
    for y in (326,342,358): line((447,y),(513,y),(52,65,58),4)
    poly([(441,365),(475,371),(468,431),(409,444),(398,419)],(115,130,124),(175,189,180))
    poly([(485,371),(519,365),(562,419),(551,444),(492,431)],(115,130,124),(175,189,180))
    for x in (424,536):
        poly([(x-21,431),(x+21,431),(x+29,495),(x-32,495)],(78,93,85),(151,168,156))
        line((x-14,457),(x+14,457),(37,50,45),4)
    # Arm rests and armored forearms.
    for sign in (-1,1):
        pts=[(480+sign*x,y) for x,y in [(56,237),(100,249),(127,304),(118,333),(76,314),(65,271)]]
        poly(pts,(118,131,123),(183,196,186))
        poly([(480+sign*x,y) for x,y in [(118,307),(155,329),(147,352),(104,335)]],(138,151,143),(194,205,196))
        x=480+sign*142
        poly([(x-34,351),(x+34,351),(x+30,474),(x-30,474)],(45,59,48),(99,120,103))
        cv2.ellipse(img,(x,350),(38,13),0,0,360,(101,122,105),-1,cv2.LINE_AA)
        cv2.ellipse(img,(x,338),(19,12),0,0,360,(164,178,168),-1,cv2.LINE_AA)
        for k in (-8,0,8): line((x+k,332),(x+k,343),(63,79,69),2)
    # Hood and recognizable metal mask.
    poly([(411,222),(414,158),(438,120),(480,97),(522,120),(546,158),(549,222),(521,251),(503,232),(457,232),(439,251)],(36,102,40),(68,149,67))
    poly([(430,170),(449,138),(480,126),(511,138),(530,170),(518,222),(480,241),(442,222)],(13,30,19),(30,61,34))
    poly([(447,164),(480,149),(513,164),(510,204),(499,220),(480,228),(461,220),(450,204)],(142,159,153),(211,221,214))
    poly([(447,164),(480,149),(480,180),(451,187)],(179,193,184))
    poly([(480,149),(513,164),(509,189),(480,180)],(94,112,102))
    poly([(453,178),(475,184),(473,192),(454,188)],(9,15,12)); poly([(485,184),(507,178),(506,188),(487,192)],(9,15,12))
    line((457,185),(471,188),(60,220,88),2); line((489,188),(503,185),(60,220,88),2)
    poly([(480,180),(473,202),(487,202)],(192,202,194),(84,102,91))
    for y in (207,212,217): line((469,y),(491,y),(42,55,49),2)
    for x in (457,503): cv2.circle(img,(x,200),2,(52,65,58),-1,cv2.LINE_AA)
    for x in (425,535): cv2.circle(img,(x,239),10,(135,160,151),-1,cv2.LINE_AA)
    # subtle grain/vignette
    rng=np.random.default_rng(42); grain=rng.normal(0,1.8,img.shape[:2])[...,None]; vign=np.clip(1-.48*((xx-480)/480)**2-.25*((yy-300)/300)**2,.35,1)[...,None]
    img=np.clip((img.astype(float)+grain)*vign,0,255).astype(np.uint8)
    return cv2.resize(img,(w,h),interpolation=cv2.INTER_AREA)

def fit_scene(img, max_side=960):
    h,w=img.shape[:2]
    scale=min(1.,max_side/max(h,w))
    return cv2.resize(img,(max(1,round(w*scale)),max(1,round(h*scale))),interpolation=cv2.INTER_AREA) if scale<1 else img

MODES=['THRONE']

class Scene:
    def __init__(self):
        self.video=None; self.image=None; self.mode=0; self.tint=(65,255,90)
        for path in (ASSETS/'doom_throne.mp4',ASSETS/'videos'/'doom_throne.mp4'):
            if path.exists():
                v=cv2.VideoCapture(str(path)); ok,f=v.read()
                if ok:
                    self.video=v; self.image=fit_scene(f)
                    rate=v.get(cv2.CAP_PROP_FPS)
                    self.fps=rate if np.isfinite(rate) and rate>0 else 24.
                    count=v.get(cv2.CAP_PROP_FRAME_COUNT)
                    self.count=int(count) if np.isfinite(count) and count>0 else 0
                    self.last_t=None; self.start_t=None; self.index=0
                    break
                v.release()
        if self.image is None:
            for path in (ASSETS/'doom_throne.png',ASSETS/'images'/'doom_throne.png'):
                if path.exists():
                    img=cv2.imread(str(path))
                    if img is not None: self.image=fit_scene(img); break
        if self.image is None: self.image=throne_art()
        self.height,self.width=self.image.shape[:2]
        self.aspect=self.width/self.height
        self.yy,self.xx=np.mgrid[:150,:240].astype(np.float32)
    def set_mode(self, which):
        # Keep legacy THRONE argument compatible, but never allow another scene.
        if isinstance(which, str) and which.upper() != 'THRONE':
            raise ValueError('This edition supports only the Doom throne scene.')
        self.mode = 0
        return 'THRONE'

    def frame(self,t,cam=None):
        return self.throne(t)

    def throne(self,t):
        if self.video is not None:
            # Restart a new summoning after the portal has been absent; otherwise
            # use the elapsed video clock, not the changing webcam frame rate.
            if self.last_t is None or t < self.last_t or t-self.last_t > .75:
                self.start_t=t
                self.video.set(cv2.CAP_PROP_POS_FRAMES,0)
                ok,f=self.video.read()
                if ok: self.image=cv2.resize(f,(self.width,self.height),interpolation=cv2.INTER_AREA)
                self.index=0
            self.last_t=t
            target=int(max(0,t-self.start_t)*self.fps+1e-6)
            if self.count: target%=self.count
            if target!=self.index:
                if target < self.index or target-self.index>6:
                    self.video.set(cv2.CAP_PROP_POS_FRAMES,target)
                    ok,f=self.video.read()
                else:
                    ok=False; f=None
                    for _ in range(target-self.index):
                        ok,f=self.video.read()
                        if not ok: break
                if not ok:
                    self.video.set(cv2.CAP_PROP_POS_FRAMES,0); ok,f=self.video.read(); target=0
                    if not self.count: self.start_t=t
                if ok:
                    self.image=cv2.resize(f,(self.width,self.height),interpolation=cv2.INTER_AREA)
                    self.index=target
            return self.image
        fog=(np.sin(self.xx*.05+self.yy*.045+t*.6)+np.sin(self.xx*.023-self.yy*.08-t*.4)+2)*.25
        fog*=np.clip((self.yy-65)/85,0,1)*.065
        f=cv2.resize(fog,(self.width,self.height))[...,None]; col=np.array([72,115,75],np.float32)
        return np.clip(self.image*(1-f)+col*f,0,255).astype(np.uint8)
    def close(self):
        if self.video is not None: self.video.release()
