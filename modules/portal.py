from dataclasses import dataclass
import math
import numpy as np
import config as C

@dataclass
class Portal:
    center: np.ndarray
    width: float
    height: float
    angle: float=0.
    def corners(self):
        x,y=self.width/2,self.height/2
        p=np.array([[-x,-y],[x,-y],[x,y],[-x,y]],np.float32)
        c,s=np.cos(self.angle),np.sin(self.angle)
        return (p@np.array([[c,s],[-s,c]])+self.center).astype(np.float32)
    def copy(self): return Portal(self.center.copy(),self.width,self.height,self.angle)

def pair(a,b):
    v=np.asarray(b)-a
    return (np.asarray(a)+b)/2,max(float(np.linalg.norm(v)),1.),math.atan2(v[1],v[0])

def initial(a,b,aspect=16/10,lock=True):
    center,d,_=pair(a,b); delta=np.abs(np.asarray(b)-a)
    w=max(35.,float(delta[0])); h=max(25.,float(delta[1]))
    if lock: w=d*aspect/math.sqrt(1+aspect**2); h=w/aspect
    return Portal(center,w,h)

class Manipulator:
    def __init__(self,portal,a,b): self.base=portal.copy(); self.start=pair(a,b)
    def target(self,a,b):
        mid,d,ang=pair(a,b); origin,d0,ang0=self.start
        scale=float(np.clip(d/d0,C.MIN_SCALE,C.MAX_SCALE)); angle=(ang-ang0+math.pi)%(2*math.pi)-math.pi
        c,s=math.cos(angle),math.sin(angle); offset=self.base.center-origin
        rotated=np.array([c*offset[0]-s*offset[1],s*offset[0]+c*offset[1]])*scale
        return Portal(mid+rotated,self.base.width*scale,self.base.height*scale,self.base.angle+angle)

def smooth(current,target,dt):
    f=1-math.exp(-max(dt,0)/.055); da=(target.angle-current.angle+math.pi)%(2*math.pi)-math.pi
    return Portal(current.center+(target.center-current.center)*f,current.width+(target.width-current.width)*f,current.height+(target.height-current.height)*f,current.angle+da*f)
