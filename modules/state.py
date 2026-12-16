"""Two-hand spread control: no pinch gesture is required or used."""
import math
import numpy as np
import config as C
from .gestures import crossed, rectangle, length
from .portal import Portal, initial, smooth, pair


class Experience:
    def __init__(self, aspect_lock=True, aspect=16/10):
        self.aspect_lock = aspect_lock
        self.aspect = aspect
        self.viewport = None
        self.reset()

    def reset(self):
        self.state = 'IDLE'
        self.portal = self.manip = None
        self.timer = {}
        self.reveal = self.circle_fade = 0.
        self.opened = False
        self.mode = None
        self.events = []
        self.full_mix = self.full_goal = 0.

    def hold(self, name, condition, dt, threshold):
        self.timer[name] = self.timer.get(name, 0.) + dt if condition else 0.
        return self.timer[name] >= threshold

    def manual(self, w, h):
        self.reset()
        self.viewport=(w,h)
        width=min(w*.55,h*.68*self.aspect)
        self.portal=Portal(np.array([w/2,h/2]),width,width/self.aspect)
        self.state='LOCKED'; self.reveal=1.; self.opened=True; self.circle_fade=1.

    @staticmethod
    def points(hands):
        return [h.palm for h in hands]

    def spread(self,a,b):
        if self.viewport is None: return 0.
        return abs(float(b[0]-a[0]))/max(1.,self.viewport[0])

    def spread_target(self, a, b):
        """Absolute, screen-relative size; independent of grab history."""
        w,h=self.viewport
        span=self.spread(a,b)
        # Distance, not horizontal projection, controls floating sheet size.
        distance=length(b-a)/max(1.,w)
        k=float(np.clip((distance-C.SMALL_SPREAD)/(C.FULLSCREEN_SPREAD-C.SMALL_SPREAD),0.,1.))
        max_width=min(w*.85,h*.90*self.aspect)
        min_width=min(w*C.SMALL_SHEET_WIDTH,max_width)
        width=min_width+(max_width-min_width)*k
        mid=(a+b)/2
        # Treat the palm pair as an axis: swapping tracking identities must not
        # flip the sheet. Select the equivalent angle nearest the current angle.
        previous=self.portal.angle if self.portal is not None else 0.
        if length(b-a)<max(12.,w*.035):
            angle=previous  # avoid unstable angles when palms nearly overlap
        else:
            raw=math.atan2(float(b[1]-a[1]),float(b[0]-a[0]))
            angle=previous+(raw-previous+math.pi/2)%math.pi-math.pi/2
        height=width/self.aspect
        # Clamp using rotated extents when possible. If the tilted sheet is
        # larger than a viewport dimension, center that dimension instead.
        c,s=abs(math.cos(angle)),abs(math.sin(angle))
        extent=np.array([(c*width+s*height)/2,(s*width+c*height)/2])
        bounds=np.array([w,h],float)
        margin=np.minimum(extent,bounds/2)
        center=np.clip(mid,margin,bounds-margin)
        # Fullscreen deliberately remains a horizontal arm-spread gesture.
        fill=float(np.clip((span-C.FULLSCREEN_START)/(C.FULLSCREEN_SPREAD-C.FULLSCREEN_START),0.,1.))
        return Portal(center,width,height,angle),fill

    def grab(self,hands):
        a,b=self.points(hands)
        self.manip=(self.portal.copy(),pair(a,b),self.spread(a,b),self.full_goal)
        self.mode='HANDS'

    def summon(self,hands,frame=False):
        a,b=self.points(hands)
        if self.viewport is not None:
            self.portal,self.full_goal=self.spread_target(a,b)
        elif frame:
            self.portal=initial(hands[0].anchor,hands[1].anchor,aspect=self.aspect,lock=self.aspect_lock)
        else:
            mid,d,_=pair(a,b)
            width=max(35.,d*.72)
            self.portal=Portal(mid,width,width/self.aspect)
        self.state='OPENING'; self.reveal=.12; self.opened=False
        self.grab(hands); self.timer.clear()

    def display_portal(self,w,h):
        """Morph to monitor geometry without stretching the source movie."""
        if self.portal is None: return None
        p=self.portal; k=self.full_mix
        # Blend toward the nearest upright angle rather than unwinding turns.
        upright_delta=(-p.angle+math.pi)%(2*math.pi)-math.pi
        angle=0. if k>=.997 else p.angle+upright_delta*k
        return Portal(p.center*(1-k)+np.array([w/2,h/2])*k,
                      p.width*(1-k)+(w+2)*k,p.height*(1-k)+(h+2)*k,angle)

    def update(self,hands,dt,viewport=None):
        if viewport is not None: self.viewport=viewport
        dt=min(max(dt,0),.1); self.events=[]
        two=len(hands)==2
        fists=two and all(h.fist for h in hands)
        valid=two and not fists
        gap=length(hands[0].palm-hands[1].palm) if valid else 0.
        size=(hands[0].size+hands[1].size)/2 if valid else 1.
        cross_pose=crossed(hands)
        framed=valid and not any(h.fist for h in hands) and rectangle(hands)
        opened_palms=valid and not cross_pose and gap>(size*.25 if self.viewport else size*1.6) and all(sum(h.extended(i) for i in (5,9,13,17))>=3 for h in hands)
        if self.state in ('IDLE','MAGIC'):
            if self.state=='IDLE' and self.hold('cross',cross_pose,dt,C.CROSS_HOLD):
                self.state='MAGIC'; self.timer.clear()
            elif self.hold('frame',framed,dt,C.FRAME_HOLD):
                self.summon(hands,True)
            elif self.state=='MAGIC' and self.hold('open',opened_palms,dt,C.FRAME_HOLD):
                self.summon(hands)
        elif self.state in ('OPENING','ACTIVE','LOCKED'):
            if self.hold('fists',fists,dt,C.FIST_HOLD):
                self.state='CLOSING'; self.manip=None; self.mode=None; self.full_goal=0.
            elif not valid:
                self.manip=None; self.mode=None; self.timer['grab']=0.; self.state='LOCKED'
            elif self.viewport is not None:
                # Current hand spacing directly controls size, even with wrists close.
                # No regrip, initial-distance multiplier or pinch requirement.
                a,b=self.points(hands)
                target,self.full_goal=self.spread_target(a,b)
                self.portal=smooth(self.portal,target,dt)
                if self.manip is None: self.grab(hands)
                self.state='ACTIVE' if self.opened else 'OPENING'
            elif self.manip is None:
                if self.hold('grab',True,dt,.12):
                    self.grab(hands); self.state='ACTIVE' if self.opened else 'OPENING'; self.timer['grab']=0.
            else:
                a,b=self.points(hands); mid,d,ang=pair(a,b)
                base,(origin,d0,ang0),span0,fill0=self.manip
                scale=float(np.clip(d/d0,24./base.width,4000./base.width))
                delta=(ang-ang0+math.pi)%(2*math.pi)-math.pi
                c,s=math.cos(delta),math.sin(delta); off=base.center-origin
                target=Portal(mid+scale*np.array([c*off[0]-s*off[1],s*off[0]+c*off[1]]),base.width*scale,base.height*scale,base.angle+delta)
                self.portal=smooth(self.portal,target,dt)
        elif self.state=='CLOSING':
            self.reveal=max(0.,self.reveal-dt*3)
            self.portal.width*=math.exp(-dt*5); self.portal.height*=math.exp(-dt*5)
            if self.reveal<=0: self.reset()
        if self.portal is not None and self.state!='CLOSING' and not self.opened:
            self.reveal=min(1.,self.reveal+dt*5)
            if self.reveal>=1.:
                self.opened=True
                if self.state=='OPENING': self.state='ACTIVE'
        self.full_mix+=(self.full_goal-self.full_mix)*(1-math.exp(-dt/.075))
        if abs(self.full_goal-self.full_mix)<.003: self.full_mix=self.full_goal
        target=1. if self.state in ('MAGIC','OPENING','ACTIVE','LOCKED') else 0.
        self.circle_fade+=(target-self.circle_fade)*min(1.,dt*12)
