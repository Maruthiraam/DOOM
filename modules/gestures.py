from collections import deque
from dataclasses import dataclass
import numpy as np


def length(v): return float(np.linalg.norm(v))
def unit(v): return v / max(length(v), 1e-6)
def angle(a,b): return float(np.degrees(np.arccos(np.clip(np.dot(unit(a),unit(b)),-1,1))))

@dataclass
class Hand:
    points: np.ndarray  # x,y,z in pixel-like units, mirrored screen coordinates
    label: str = ''
    @property
    def wrist(self): return self.points[0,:2]
    @property
    def palm(self): return self.points[[0,5,9,13,17],:2].mean(axis=0)
    @property
    def size(self): return max(8.,length(self.points[9,:2]-self.wrist),length(self.points[5,:2]-self.points[17,:2]))
    @property
    def axis(self): return unit(self.points[9,:2]-self.wrist)
    @property
    def anchor(self): return self.points[2,:2]  # thumb base / L corner
    @property
    def pinch_anchor(self): return self.points[[4,8],:2].mean(axis=0)
    def extended(self, finger):
        a,b,c,d=self.points[[finger,finger+1,finger+2,finger+3]]
        return angle(b-a,c-b)<48 and angle(c-b,d-c)<55 and length(d-self.points[0])>length(b-self.points[0])*.98
    @property
    def pinch(self): return length(self.points[4,:2]-self.points[8,:2]) < .29*self.size
    @property
    def fist(self):
        return sum(self.extended(i) for i in (5,9,13,17))==0 and all(length(self.points[i,:2]-self.palm)<1.05*self.size for i in (8,12,16,20))
    @property
    def l_shape(self):
        p=self.points
        thumb=p[4,:2]-p[2,:2]; idx=p[8,:2]-p[5,:2]
        return (self.extended(5) and length(thumb)>.35*self.size and
                45<angle(thumb,idx)<135 and sum(self.extended(i) for i in (9,13,17))<=1 and not self.pinch)
    @property
    def tilt(self):
        a=self.points[5]-self.points[0]; b=self.points[17]-self.points[0]
        n=unit(np.cross(a,b)); return float(np.clip(abs(n[2]),.24,1))
    @property
    def roll(self):
        a=self.points[5,:2]-self.points[17,:2]; return float(np.arctan2(a[1],a[0]))


def crossed(hands):
    if len(hands)!=2: return False
    a,b=hands; s=(a.size+b.size)/2
    # Wrist proximity plus opposing palm directions: avoids ordinary parallel palms.
    return length(a.wrist-b.wrist)<1.65*s and angle(a.axis,b.axis)>38 and length(a.palm-b.palm)>.20*s


def rectangle(hands):
    if len(hands)!=2 or not all(h.l_shape for h in hands): return False
    a,b=hands; s=(a.size+b.size)/2
    # Require roughly opposing L shapes with diagonal separation.
    u=a.points[8,:2]-a.points[5,:2]; v=b.points[8,:2]-b.points[5,:2]
    ta=a.points[4,:2]-a.points[2,:2]; tb=b.points[4,:2]-b.points[2,:2]
    delta=a.anchor-b.anchor
    return length(delta)>1.05*s and angle(u,v)>105 and angle(ta,tb)>105 and abs(np.dot(delta,unit(u)))>.18*s and abs(np.dot(delta,unit(ta)))>.18*s


class ClapDetector:
    """Fires when two palms slam together: a fast, large drop in palm gap (in hand-size units)."""
    def __init__(self, window=.30, cooldown=.8, drop=1.5, touch=.9):
        self.window, self.cooldown, self.drop, self.touch = window, cooldown, drop, touch
        self.hist = deque(); self.clock = 0.; self.cool = 0.
    def update(self, hands, dt):
        self.clock += dt; self.cool = max(0., self.cool-dt)
        if len(hands) != 2:
            self.hist.clear(); return None
        a, b = hands; s = (a.size+b.size)/2; gap = length(a.palm-b.palm)/s
        self.hist.append((self.clock, gap))
        while self.hist and self.clock-self.hist[0][0] > self.window: self.hist.popleft()
        peak = max(g for _, g in self.hist)
        if self.cool <= 0 and peak-gap > self.drop and gap < self.touch:
            self.cool = self.cooldown; self.hist.clear()
            return (a.palm+b.palm)/2, float(np.clip((peak-gap)/4, .4, 1.5))
        return None
