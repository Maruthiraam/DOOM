import math
import cv2
import numpy as np
from .gestures import length

ORANGE=(35,147,255); GOLD=(115,223,255); GREEN=(65,255,90); MINT=(180,255,200)
# name, circle colour, circle highlight, portal edge, portal edge highlight (BGR)
THEMES=[('SANCTUM',ORANGE,GOLD,ORANGE,GOLD),
        ('CRIMSON',(40,50,235),(120,140,255),(60,70,255),(190,200,255)),
        ('ARCANE',(255,150,40),(255,225,130),(255,200,60),(255,240,190)),
        ('VIOLET',(215,60,170),(255,150,235),(235,80,205),(255,200,245))]
def pts(p): return np.rint(p).astype(np.int32)
def point(p): return tuple(pts(p))
def polyline(img,p,c,t=1,closed=False): cv2.polylines(img,[pts(p)],closed,c,t,cv2.LINE_AA)

class Effects:
    def __init__(self,quality='medium'):
        self.rng=np.random.default_rng(7); self.particles=[]; self.limit={'low':100,'medium':260,'high':520}[quality]; self.prev={}; self.quality=quality
        self.waves=[]; self.flash=0.; self.shake=0.; self.theme=0; self.set_theme(0)
    def set_theme(self,which):
        names=[t[0] for t in THEMES]
        self.theme=names.index(which.upper()) if isinstance(which,str) else int(which)%len(THEMES)
        _,self.c1,self.c2,self.e1,self.e2=THEMES[self.theme]; return THEMES[self.theme][0]
    def cycle_theme(self): return self.set_theme(self.theme+1)
    def shockwave(self,center,strength=1.):
        self.waves.append([np.array(center,float),0.,float(strength)]); self.flash=min(1.,self.flash+.55*strength); self.shake=min(14.,self.shake+9*strength)
        self.emit(center,self.e2,70,520*strength)
    def bolt(self,layer,a,b,power=1.,depth=5):
        a=np.asarray(a,float); b=np.asarray(b,float); pts=[a,b]; disp=np.linalg.norm(b-a)*.16
        for _ in range(depth):
            new=[pts[0]]
            for p,q in zip(pts,pts[1:]):
                d=q-p; n=np.array([-d[1],d[0]])/max(np.linalg.norm(d),1e-6); new+=[(p+q)/2+n*self.rng.normal(0,disp),q]
            pts=new; disp*=.55
        P=np.array(pts); glow=tuple(int(x*power) for x in self.e1); core=tuple(int(255*power) for _ in range(3))
        polyline(layer,P,glow,3); polyline(layer,P,core,1)
        if self.rng.random()<.6:   # one forked branch
            i=int(self.rng.integers(len(P)//4,3*len(P)//4)); end=P[i]+(P[i]-a)*.0+self.rng.normal(0,np.linalg.norm(b-a)*.12,2)
            polyline(layer,np.array([P[i],(P[i]+end)/2+self.rng.normal(0,6,2),end]),glow,1)
    def arcs(self,layer,hands,power):
        a,b=hands; v=b.palm-a.palm; d=np.linalg.norm(v)
        r=np.clip(a.size*1.6,22,145)*.55
        if d<r*2.4 or self.rng.random()<.25: return
        u=v/d
        for _ in range(1+int(self.rng.random()<.5)): self.bolt(layer,a.palm+u*r,b.palm-u*r,power)
    def sparkle(self,hands,dt,w):
        seen=set()
        for i,hand in enumerate(hands):
            tip=hand.points[8,:2].copy(); seen.add(i)
            if i in self.prev:
                speed=np.linalg.norm(tip-self.prev[i])/max(dt,.001)
                if speed>w*.18: self.emit(tip,self.e2 if self.rng.random()<.5 else self.c2,min(8,max(2,int(speed/w*7))),85+speed*.12)
            self.prev[i]=tip
        for k in [k for k in self.prev if k not in seen]: del self.prev[k]

    def portal_sparkle(self, portal, hands, dt):
        if portal is None: return
        corners=portal.corners()
        # Subtle twinkles from the four sheet corners.
        for c in corners:
            if self.rng.random() < min(1., dt*12):
                jitter=self.rng.normal(0, 4, 2)
                self.emit(c+jitter, self.c2 if self.rng.random()<.5 else self.e2, count=2, speed=55)
        # Extra sparkles from active pinch points or nearby hands.
        for hand in hands:
            anchor = hand.points[8,:2]
            if self.rng.random() < min(1., dt*14):
                self.emit(anchor, self.c2, count=3, speed=85)
    def emit(self,p,color,count=4,speed=100):
        for _ in range(min(count,max(0,self.limit-len(self.particles)))):
            a=self.rng.uniform(0,2*np.pi); v=np.array([np.cos(a),np.sin(a)])*self.rng.uniform(speed*.15,speed)
            life=self.rng.uniform(.25,.85); self.particles.append([np.array(p,dtype=float),v,life,life,color])
    def circle(self,layer,hand,t,fade):
        c=hand.palm; r=np.clip(hand.size*1.6,22,145)*(.6+.4*fade); tilt=hand.tilt; roll=hand.roll
        co,si=math.cos(roll),math.sin(roll); mat=np.array([[co,si],[-si,co]])
        def transform(a,rad): return np.stack([np.cos(a)*rad,np.sin(a)*rad*tilt],-1)@mat+c
        def line(a,rad,col=None,th=1,closed=True): polyline(layer,transform(a,rad),tuple(int(x*fade) for x in (col or self.c1)),th,closed)
        base=np.linspace(0,2*np.pi,100,endpoint=False)
        for rr in (1,.94,.77,.71,.46,.39): line(base,r*rr,self.c2 if rr in (1,.71,.39) else self.c1,2 if rr==1 else 1)
        for n,rate,rad in [(3,.85,.72),(3,-.67,.72),(6,.32,.94),(4,-.54,.46)]: line(np.arange(n)*2*np.pi/n+t*rate,r*rad)
        for k in range(36):
            a=k*2*np.pi/36-t*.25; q=transform(np.array([a,a]),r*np.array([.81,.89])); polyline(layer,q,self.c1,1)
            if k%3==0:
                glyph=transform(np.array([a-.035,a,a+.035]),r*np.array([.84,.91,.84])); polyline(layer,glyph,self.c2,1)
        for k in range(12):
            a=k*2*np.pi/12+t*.6; q=transform(np.array([a,a+.18]),r*.98); polyline(layer,q,self.c2,2)
        if self.rng.random()<.8: self.emit(transform(np.array([self.rng.uniform(0,2*np.pi)]),r)[0],self.c1,2,hand.size*3)
    def portal(self,frame,layer,portal,scene,t,reveal):
        corners=portal.corners(); h,w=frame.shape[:2]
        if min(portal.width,portal.height)>4 and reveal>.001:
            sh,sw=scene.shape[:2]; src=np.float32([[0,0],[sw-1,0],[sw-1,sh-1],[0,sh-1]])
            # Crop-to-fill for unlocked aspect ratio, rather than stretching Doom.
            aspect=portal.width/portal.height; desired=sw/sh
            if aspect>desired:
                nh=sw/aspect; y=(sh-nh)/2; src[:,1]=[y,y,y+nh-1,y+nh-1]
            else:
                nw=sh*aspect; x=(sw-nw)/2; src[:,0]=[x,x+nw-1,x+nw-1,x]
            H=cv2.getPerspectiveTransform(src,corners)
            warped=cv2.warpPerspective(scene,H,(w,h))
            mask=np.zeros((h,w),np.uint8)
            # A flat video sheet with a crisp, antialiased silhouette. No coloured frame.
            cv2.fillConvexPoly(mask,pts(corners),255,cv2.LINE_AA)
            a=mask[...,None].astype(np.float32)/255*float(np.clip(reveal,0,1))
            frame[:]=np.clip(frame*(1-a)+warped*a,0,255).astype(np.uint8)
    def render(self,frame,hands,experience,scene,t,dt,occlusion=True):
        original=frame.copy(); layer=np.zeros_like(frame); scene.tint=self.e1
        if experience.portal is not None:
            content=scene.frame(t)
            display=experience.display_portal(frame.shape[1],frame.shape[0])
            # At full expansion show the movie only. Tracking continues on the raw camera.
            if experience.full_mix>=.997 and experience.reveal>=.999:
                h,w=frame.shape[:2]; sh,sw=content.shape[:2]
                if sw*h>sh*w:
                    n=max(1,round(sh*w/h)); x=(sw-n)//2; crop=content[:,x:x+n]
                else:
                    n=max(1,round(sw*h/w)); y=(sh-n)//2; crop=content[y:y+n,:]
                self.particles.clear(); self.prev.clear(); self.waves.clear(); self.flash=0.; self.shake=0.
                return cv2.resize(crop,(w,h),interpolation=cv2.INTER_LINEAR)
            self.portal(frame,layer,display,content,t,experience.reveal)
        if experience.circle_fade>.02:
            for hand in hands:
                self.circle(layer,hand,t,experience.circle_fade)
            # Keep the circles on the palms, but avoid lightning across the movie.
            if experience.portal is None and len(hands)==2:
                self.arcs(layer,hands,experience.circle_fade)
        # Hand-wave sparkles can appear even before the circles fully activate.
        if hands and (experience.circle_fade>.02 or experience.state=='IDLE'):
            self.sparkle(hands,dt,frame.shape[1])
        else:
            self.prev.clear()
        if experience.portal is not None:
            self.portal_sparkle(display,hands,dt)
        alive_waves=[]
        for c,age,strength in self.waves:
            age+=dt
            if age>.75: continue
            k=age/.75; rad=k*frame.shape[1]*.55*strength; fade=(1-k)**1.4; col=tuple(int(x*fade) for x in self.e2)
            cv2.circle(layer,point(c),max(1,int(rad)),col,max(1,int(9*(1-k))),cv2.LINE_AA)
            cv2.circle(layer,point(c),max(1,int(rad*.82)),tuple(int(x*fade) for x in self.e1),2,cv2.LINE_AA)
            for j in range(24):
                a=j*np.pi/12+age*2; q=c+np.array([np.cos(a),np.sin(a)])*rad*.9; q2=c+np.array([np.cos(a),np.sin(a)])*rad*1.04; cv2.line(layer,point(q),point(q2),col,2,cv2.LINE_AA)
            alive_waves.append([c,age,strength])
        self.waves=alive_waves
        alive=[]
        for p,v,life,total,color in self.particles:
            life-=dt
            if life<=0: continue
            old=p.copy(); p+=v*dt; v[1]+=35*dt
            c=tuple(int(x*(life/total)**.7) for x in color); cv2.line(layer,point(old),point(p),c,1,cv2.LINE_AA)
            cv2.circle(layer,point(p),1,c,-1,cv2.LINE_AA); alive.append([p,v,life,total,color])
        self.particles=alive
        # Quarter/half-resolution bloom keeps the CPU path reasonably lightweight.
        h,w=frame.shape[:2]; small=cv2.resize(layer,(max(1,w//3),max(1,h//3)))
        bloom=cv2.resize(cv2.GaussianBlur(small,(0,0),3),(w,h)); wide=cv2.resize(cv2.GaussianBlur(small,(0,0),9),(w,h))
        lit=cv2.addWeighted(frame,1,wide,.42,0)
        if self.flash>.02: lit=cv2.convertScaleAbs(lit,alpha=1+.7*self.flash,beta=40*self.flash)
        self.flash*=np.exp(-dt*6)
        if occlusion and hands and experience.portal is not None:
            mask=np.zeros((h,w),np.uint8)
            # Approximate palm + finger capsules, not a true segmentation mask.
            for hand in hands:
                p=hand.points[:,:2]; cv2.fillConvexPoly(mask,cv2.convexHull(pts(p[[0,1,2,5,9,13,17]])),255,cv2.LINE_AA)
                for chain in ([1,2,3,4],[5,6,7,8],[9,10,11,12],[13,14,15,16],[17,18,19,20]):
                    for a,b in zip(chain,chain[1:]): cv2.line(mask,point(p[a]),point(p[b]),255,max(3,int(hand.size*.18)),cv2.LINE_AA)
            a=cv2.GaussianBlur(mask,(5,5),0)[...,None]/255.; lit=np.clip(lit*(1-a)+original*a,0,255).astype(np.uint8)
        out=cv2.add(cv2.addWeighted(lit,1,bloom,.9,0),layer)
        if self.shake>.4:
            m=np.float32([[1,0,self.rng.uniform(-1,1)*self.shake],[0,1,self.rng.uniform(-1,1)*self.shake]])
            out=cv2.warpAffine(out,m,(w,h),borderMode=cv2.BORDER_REFLECT)
        self.shake*=np.exp(-dt*7)
        return out
