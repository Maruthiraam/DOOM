"""Optional synthesized sounds; no external media needed."""
import numpy as np
class Audio:
    def __init__(self,enabled=True):
        self.enabled=enabled; self.sounds={}; self.pygame=None
        if not enabled: return
        try:
            import pygame
            pygame.mixer.init(frequency=22050,size=-16,channels=2,buffer=512); self.pygame=pygame
            sr=pygame.mixer.get_init()[0]
            for name,dur,f0,f1 in [('MAGIC',.65,180,780),('OPENING',.8,100,390),('ACTIVE',.75,60,130),('CLOSING',.65,340,65)]:
                t=np.arange(int(sr*dur))/sr; phase=2*np.pi*(f0*t+(f1-f0)*t*t/(2*dur)); env=np.sin(np.pi*t/dur)**1.5
                wave=(np.sin(phase)+.35*np.sin(phase*1.5)+.22*np.sin(phase*.5))*env*.23
                arr=np.int16(np.clip(wave,-1,1)*32767); self.sounds[name]=pygame.sndarray.make_sound(np.ascontiguousarray(np.stack([arr,arr],1)))
            rng=np.random.default_rng(5); n=int(sr*.5); t=np.arange(n)/sr
            thump=np.sin(2*np.pi*(95*t-110*t*t))*np.exp(-t*9)*.9; crack=rng.normal(0,1,n)*np.exp(-t*22)*.55
            self._add('CLAP',(thump+crack)*.7)
            t=np.arange(int(sr*.35))/sr; arp=sum(np.sin(2*np.pi*f*t)*np.clip((t-i*.07)*40,0,1)*np.exp(-np.maximum(t-i*.07,0)*14) for i,f in enumerate((520,660,880)))
            self._add('THEME',arp*.16)
            t=np.arange(int(sr*.6))/sr; sweep=np.sin(2*np.pi*(240*t+420*t*t))*np.sin(np.pi*t/.6)**2*.25+rng.normal(0,1,len(t))*np.sin(np.pi*t/.6)**3*.08
            self._add('SCENE',sweep)
        except Exception as e: print('Audio unavailable; continuing silently:',e); self.enabled=False
    def _add(self,name,wave):
        arr=np.int16(np.clip(wave,-1,1)*32767); self.sounds[name]=self.pygame.sndarray.make_sound(np.ascontiguousarray(np.stack([arr,arr],1)))
    def play(self,name):
        if self.enabled and name in self.sounds: self.sounds[name].play()
    def transition(self,state):
        if self.enabled and state in self.sounds: self.sounds[state].play()
    def toggle(self): self.enabled=not self.enabled and bool(self.sounds)
    def close(self):
        if self.pygame: self.pygame.mixer.quit()
