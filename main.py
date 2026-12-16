import argparse, sys, time
import cv2
import numpy as np
from modules.state import Experience
from modules.scene import Scene
from modules.effects import Effects, point
from modules.gestures import Hand, crossed, rectangle
from modules.portal import initial, Manipulator
from modules.audio import Audio
from modules.features import Features
from modules.effects import THEMES
from modules.scene import MODES

WINDOW='DOOM | Mystic Portal AR'

def arguments():
    p=argparse.ArgumentParser(description=WINDOW); p.add_argument('--camera',type=int,default=0); p.add_argument('--width',type=int,default=960); p.add_argument('--height',type=int,default=540); p.add_argument('--quality',choices=['low','medium','high'],default='medium'); p.add_argument('--debug',action='store_true'); p.add_argument('--fullscreen',action='store_true'); p.add_argument('--no-audio',action='store_true'); p.add_argument('--no-low-light',action='store_true',help='Disable automatic detector-only low-light enhancement'); p.add_argument('--no-occlusion',action='store_true'); p.add_argument('--free-aspect',action='store_true'); p.add_argument('--theme',default='SANCTUM',choices=[t[0] for t in THEMES]+[t[0].lower() for t in THEMES]); p.add_argument('--scene',default='THRONE',choices=MODES+[m.lower() for m in MODES],help='Doom throne (only scene)'); p.add_argument('--demo',action='store_true',help='No webcam or MediaPipe required; synthetic preview'); p.add_argument('--preview',help='Write a single synthetic PNG preview and exit'); p.add_argument('--download-model',action='store_true'); return p.parse_args()


def demo_hand(center,scale=1,angle=0):
    p=np.array([[0,40],[-16,22],[-25,12],[-40,12],[-55,12],[-15,0],[-15,-22],[-15,-42],[-15,-62],[0,-3],[0,-29],[0,-49],[0,-68],[15,0],[15,-24],[15,-43],[15,-58],[28,6],[28,-13],[28,-29],[28,-41]],dtype=float)
    c,s=np.cos(angle),np.sin(angle); p=p@np.array([[c,s],[-s,c]])*scale+center
    return Hand(np.column_stack([p,np.zeros(21)]))

def demo_frame(w,h,t,exp):
    # Synthetic test display, not a webcam simulation of tracking accuracy.
    frame=np.zeros((h,w,3),np.uint8); frame[:]=(14,20,20)
    for k,col in enumerate(((60,60,230),(60,200,240),(230,140,40))):
        cv2.circle(frame,(int(w*(.5+.38*np.sin(t*.5+k*2.1))),int(h*(.5+.35*np.cos(t*.4+k*1.7)))),int(h*.09),col,-1,cv2.LINE_AA)
    for x in range(0,w,60): cv2.line(frame,(x,0),(x,h),(23,33,30),1)
    for y in range(0,h,60): cv2.line(frame,(0,y),(w,y),(23,33,30),1)
    factor=.78+.18*np.sin(t*.85); a=np.array([w/2-w*.29*factor,h/2-h*.27*factor]); b=np.array([w/2+w*.29*factor,h/2+h*.27*factor]); exp.portal=initial(a,b,aspect=exp.aspect,lock=exp.aspect_lock); exp.portal.angle=.13*np.sin(t*.6); exp.reveal=1.; exp.circle_fade=1.; exp.state='ACTIVE'
    step=int(t//6)   # showcase: clap and magic theme, every 6 s
    if step!=getattr(exp,'_show',-1):
        exp._show=step; exp.events=[('CLAP',np.array([w/2,h/2]),1.)] if step else []
    return frame,[demo_hand(a,.8,t*.25),demo_hand(b,.8,-t*.3)]


def debug_view(frame,hands,exp,fps):
    for hand in hands:
        for chain in ([0,1,2,3,4],[0,5,6,7,8],[0,9,10,11,12],[0,13,14,15,16],[0,17,18,19,20],[5,9,13,17]):
            for a,b in zip(chain,chain[1:]): cv2.line(frame,point(hand.points[a,:2]),point(hand.points[b,:2]),(210,190,80),1,cv2.LINE_AA)
        for p in hand.points: cv2.circle(frame,point(p[:2]),3,(255,255,255),-1,cv2.LINE_AA)
        cv2.putText(frame,f'{hand.label} L:{int(hand.l_shape)} P:{int(hand.pinch)} F:{int(hand.fist)}',point(hand.wrist+[0,20]),0,.42,(255,255,255),1,cv2.LINE_AA)
    gap=np.linalg.norm(hands[0].palm-hands[1].palm) if len(hands)==2 else 0
    lines=[f'{exp.state} | FPS {fps:.1f} | Hands {len(hands)}',f'Cross {crossed(hands)} | Rectangle {rectangle(hands)} | Palm gap {gap:.0f}px | Reveal {exp.reveal:.2f}']
    if exp.portal:
        lines.append(f'Portal {exp.portal.width:.0f} x {exp.portal.height:.0f} | angle {np.degrees(exp.portal.angle):.0f} deg')
        if exp.state in ('OPENING','ACTIVE','LOCKED'):
            lines.append('Spread hands / bring hands closer' if exp.manip is not None else 'Show both hands to resume')
    cv2.rectangle(frame,(0,0),(min(frame.shape[1],660),25+len(lines)*23),(10,22,18),-1)
    for i,line in enumerate(lines): cv2.putText(frame,line,(10,24+i*23),0,.55,(120,255,165),1,cv2.LINE_AA)


def main():
    args=arguments()
    if args.download_model:
        from modules.tracking import download_model
        print(download_model()); return 0
    if args.fullscreen and not args.preview:
        from doom_cinematic import main as cinematic_main
        return cinematic_main(args)
    scene=Scene(); exp=Experience(not args.free_aspect,scene.aspect); effects=Effects(args.quality); effects.set_theme('SANCTUM'); scene.set_mode(args.scene)
    if args.preview:
        frame,hands=demo_frame(args.width,args.height,1.3,exp)
        for i in range(24): frame,hands=demo_frame(args.width,args.height,1.3+i/30,exp); out=effects.render(frame,hands,exp,scene,1.3+i/30,1/30,False)
        if not cv2.imwrite(args.preview,out): raise RuntimeError('Could not write preview')
        scene.close(); return 0
    tracker=cap=None; audio=Audio(not args.no_audio); features=Features(effects,scene,audio); camera=args.camera; debug=args.debug; full=args.fullscreen
    def open_camera(index):
        cap=cv2.VideoCapture(index); cap.set(cv2.CAP_PROP_FRAME_WIDTH,args.width); cap.set(cv2.CAP_PROP_FRAME_HEIGHT,args.height); cap.set(cv2.CAP_PROP_BUFFERSIZE,1)
        if not cap.isOpened(): cap.release(); raise RuntimeError(f'Cannot open camera {index}. Close other apps, check permissions, or try --camera 1.')
        return cap
    try:
        if not args.demo:
            from modules.tracking import Tracker
            tracker=Tracker(low_light=not args.no_low_light); cap=open_camera(camera)
        cv2.namedWindow(WINDOW,cv2.WINDOW_NORMAL)
        if full: cv2.setWindowProperty(WINDOW,cv2.WND_PROP_FULLSCREEN,cv2.WINDOW_FULLSCREEN)
        start=last=time.monotonic(); fps=30.; misses=0
        while True:
            now=time.monotonic(); dt=min(max(now-last,.001),.1); last=now; t=now-start; fps=.9*fps+.1/max(dt,.001)
            if args.demo: frame,hands=demo_frame(args.width,args.height,t,exp)
            else:
                ok,frame=cap.read()
                if not ok:
                    misses+=1
                    if misses>30: raise RuntimeError('Camera stopped returning frames.')
                    time.sleep(.025); continue
                misses=0; frame=cv2.flip(frame,1); hands=tracker.update(frame,dt)
                before=exp.state; exp.update(hands,dt,(frame.shape[1],frame.shape[0]))
                if exp.state!=before: audio.transition(exp.state)
            features.consume(exp)
            out=effects.render(frame,hands if args.demo else tracker.render_hands,exp,scene,t,dt,not args.no_occlusion and not args.demo)
            features.capture(out)
            if debug: debug_view(out,hands,exp,fps)
            if debug or features.help: features.overlay(out,dt)
            else: features.toasts.clear()
            if args.demo: cv2.putText(out,'SYNTHETIC PREVIEW - NO CAMERA',(10,out.shape[0]-15),0,.5,(170,230,180),1,cv2.LINE_AA)
            cv2.imshow(WINDOW,out); key=cv2.waitKey(1)&255
            if key in (ord('q'),27): break
            if key==ord('d'): debug=not debug
            features.key(chr(key).lower())
            if key==ord('r'): scene.set_mode('THRONE'); exp.reset(); effects.particles.clear()
            if key==ord('p'): scene.set_mode('THRONE'); exp.manual(out.shape[1],out.shape[0])
            if key==ord('m'): audio.toggle()
            if key==ord('f'):
                full=not full; cv2.setWindowProperty(WINDOW,cv2.WND_PROP_FULLSCREEN,cv2.WINDOW_FULLSCREEN if full else cv2.WINDOW_NORMAL)
            if key==ord('c') and not args.demo:
                old=camera; cap.release(); camera=(camera+1)%4
                try: cap=open_camera(camera)
                except RuntimeError as e: print(e); camera=old; cap=open_camera(camera)
                exp.reset(); tracker.previous.clear(); tracker.render_hands.clear()
            if cv2.getWindowProperty(WINDOW,cv2.WND_PROP_VISIBLE)<1: break
    except (RuntimeError,ImportError,OSError,cv2.error) as e:
        print(f'Error: {e}\nSee README.md for setup and troubleshooting.',file=sys.stderr); return 1
    finally:
        if cap is not None: cap.release()
        if tracker is not None: tracker.close()
        if 'features' in locals(): features.stop_record()
        scene.close(); audio.close()
        try: cv2.destroyAllWindows()
        except cv2.error: pass
    return 0

if __name__=='__main__': sys.exit(main())
