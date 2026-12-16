from pathlib import Path
import time, itertools, urllib.request
import cv2
import numpy as np
from config import MODEL, MODEL_URL, SMOOTHING
from .gestures import Hand
from .lowlight import LowLightEnhancer


def download_model():
    if MODEL.exists() and MODEL.stat().st_size>100000: return MODEL
    MODEL.parent.mkdir(parents=True,exist_ok=True)
    tmp=MODEL.with_suffix('.part')
    print('Downloading official MediaPipe hand model (one time)...', flush=True)
    try:
        with urllib.request.urlopen(MODEL_URL,timeout=60) as response, tmp.open('wb') as f:
            while chunk:=response.read(65536): f.write(chunk)
        if tmp.stat().st_size<100000: raise RuntimeError('Model file too small')
        tmp.replace(MODEL)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise
    return MODEL

def visual_hands(found, previous, now, hold=.15):
    """Hold the last location briefly for rendering, never for gesture decisions."""
    return [found[k] if k in found else previous[k][0]
            for k in ('A', 'B')
            if k in found or (k in previous and now-previous[k][1] <= hold)]


class Tracker:
    def __init__(self, low_light=True):
        import mediapipe as mp
        self.enhancer = LowLightEnhancer() if low_light else None
        self.mp=mp; vision=mp.tasks.vision
        self.detector=vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=str(download_model())),
            running_mode=vision.RunningMode.VIDEO,num_hands=2,min_hand_detection_confidence=.35 if low_light else .55,
            min_hand_presence_confidence=.35 if low_light else .5,
            min_tracking_confidence=.40 if low_light else .5))
        self.previous={}; self.last_ms=-1; self.start=time.monotonic()
        self.render_hands=[]
    def update(self, frame, dt):
        h,w=frame.shape[:2]
        detection_frame = self.enhancer.apply(frame, dt) if self.enhancer else frame
        rgb=cv2.cvtColor(detection_frame,cv2.COLOR_BGR2RGB)
        stamp=max(self.last_ms+1,int((time.monotonic()-self.start)*1000)); self.last_ms=stamp
        result=self.detector.detect_for_video(self.mp.Image(image_format=self.mp.ImageFormat.SRGB,data=rgb),stamp)
        raw=[]
        for i,landmarks in enumerate(result.hand_landmarks):
            pts=np.array([[p.x*w,p.y*h,p.z*w] for p in landmarks],dtype=np.float32)
            label=result.handedness[i][0].category_name if result.handedness[i] else ''
            raw.append(Hand(pts,label))
        now=time.monotonic(); self.previous={k:v for k,v in self.previous.items() if now-v[1]<.5}
        # Assign persistent identities by minimum total predicted wrist distance, with weak label prior.
        keys=['A','B']; best=None
        for assignment in itertools.permutations(keys,len(raw)):
            cost=0.
            for k,hand in zip(assignment,raw):
                if k in self.previous:
                    old,t,velocity=self.previous[k]; pred=old.wrist+velocity*min(now-t,.12)
                    cost+=np.linalg.norm(hand.wrist-pred)+ (12 if old.label!=hand.label else 0)
                else: cost+=45
            if best is None or cost<best[0]: best=(cost,assignment)
        found={}; alpha=1-np.exp(-max(dt,.001)/SMOOTHING)
        for k,hand in zip(best[1],raw):
            velocity=np.zeros(2)
            if k in self.previous:
                old,t,vel=self.previous[k]
                if now-t<.25 and np.linalg.norm(old.wrist-hand.wrist)<w*.3:
                    hand=Hand(old.points+(hand.points-old.points)*alpha,hand.label)
                    velocity=.5*vel+.5*(hand.wrist-old.wrist)/max(now-t,.01)
            self.previous[k]=(hand,now,velocity); found[k]=hand
        self.render_hands = visual_hands(found, self.previous, now)
        return [found[k] for k in keys if k in found]
    def close(self): self.detector.close()
