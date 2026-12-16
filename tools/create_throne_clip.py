"""Render a seamless cinematic motion study from a still image; requires FFmpeg."""
import argparse, math, subprocess
from pathlib import Path
import cv2
import numpy as np

def render(source, dest, size=720, seconds=8, fps=24):
    cv2.setNumThreads(2)
    original=cv2.imread(str(source))
    if original is None: raise ValueError(f'Cannot read {source}')
    h,w=original.shape[:2]; scale=size/max(h,w)
    w,h=max(2,round(w*scale/2)*2),max(2,round(h*scale/2)*2)
    base=cv2.resize(original,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    y,x=np.mgrid[0:h,0:w].astype(np.float32); xn,yn=x/w,y/h
    rng=np.random.default_rng(42)
    fog=sum(a*cv2.resize(rng.random((n,n),dtype=np.float32),(w,h),interpolation=cv2.INTER_CUBIC) for a,n in ((.55,6),(.30,12),(.15,25)))
    lower=np.exp(-((yn-.70)/.13)**2)
    rays=np.exp(-((xn-(.88-.22*yn))/.09)**2)+.55*np.exp(-((xn-(.15+.16*yn))/.10)**2)
    vignette=np.clip(1-.24*((xn-.5)**2+(yn-.48)**2)*2,.65,1)
    torso=np.exp(-((xn-.49)/.065)**2-((yn-.365)/.052)**2)
    embers=rng.random((100,5)); dest.parent.mkdir(parents=True,exist_ok=True)
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-an','-c:v','libx264','-preset','fast','-threads','2','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(dest)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(round(seconds*fps)):
            phase=2*math.pi*i/(seconds*fps)
            z=1.025+.075*(1-math.cos(phase))/2
            cx=w*(.5+.012*math.sin(phase)); cy=h*(.49-.025*(1-math.cos(phase))/2)
            mx=(x-w/2)/z+cx; my=(y-h/2)/z+cy+torso*(.8*math.sin(phase*3))
            img=cv2.remap(base,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
            f=cv2.remap(fog,x+.06*w*math.sin(phase),y+.035*h*math.cos(phase),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
            a=np.clip((f-.25)*.24*lower,0,.20)
            img=img*(1-a[...,None])+np.array([.15,.30,.15],np.float32)*a[...,None]
            pulse=.5+.5*math.sin(phase*4+.9)
            illumination=(.027+.026*pulse)*rays+(.015+.021*pulse)*lower*f
            img+=illumination[...,None]*np.array([.40,.95,.55],np.float32)
            out=np.uint8(np.clip(img*vignette[...,None]*255,0,255)); layer=np.zeros_like(out)
            for u,v,p,r,s in embers:
                age=(i/(seconds*fps)*(1+int(s*2))+p)%1
                px=int(w*(u+.014*math.sin(phase+p*6.28))); py=int(h*(.84-v*.12-age*.18))
                brightness=math.sin(math.pi*age)**2*(.35+.65*r)
                color=tuple(int(c*brightness) for c in (42,214,124))
                cv2.circle(layer,(px,py),1+int(r>.93),color,-1,cv2.LINE_AA)
                if r>.82: cv2.line(layer,(px,py+4),(px,py),color,1,cv2.LINE_AA)
            out=cv2.add(cv2.add(out,cv2.GaussianBlur(layer,(0,0),2)),layer)
            proc.stdin.write(out.tobytes())
    finally:
        proc.stdin.close(); code=proc.wait()
    if code: raise RuntimeError(f'FFmpeg exited {code}')

if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=root/'assets/doom_throne.png'); p.add_argument('--output',type=Path,default=root/'assets/doom_throne.mp4')
    p.add_argument('--size',type=int,default=720); p.add_argument('--seconds',type=float,default=8); p.add_argument('--fps',type=int,default=24)
    a=p.parse_args(); render(a.source,a.output,a.size,a.seconds,a.fps)
