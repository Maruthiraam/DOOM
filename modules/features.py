"""Showpiece and quality-of-life features shared by both front ends:
magic theme switching, screenshots, recording, toasts and a help overlay."""
from datetime import datetime
from pathlib import Path
import cv2
import numpy as np
import config as C

KEYS = [('S', 'Save screenshot'), ('V', 'Start / stop recording'), ('H', 'Show / hide help'), ('D', 'Debug HUD'), ('R', 'Reset'), ('P', 'Show Doom manually'), ('M', 'Mute audio'), ('Q / Esc', 'Quit')]
GESTURES = [('Wave hands', 'Sparkle trails'), ('Cross wrists', 'Awaken magic circles'), ('Opposing L shapes / open palms after crossing', 'Summon Doom'), ('Spread hands', 'Enlarge to full screen'), ('Bring hands closer', 'Shrink sheet'), ('Hide either hand', 'Freeze sheet'), ('Both fists', 'Close sheet')]



class Features:
    def __init__(self, effects, scene, audio, out_dir=None):
        self.effects, self.scene, self.audio = effects, scene, audio
        self.dir = Path(out_dir) if out_dir else C.CAPTURE_DIR
        self.toasts = []; self.help = False; self.want_shot = False
        self.writer = None; self.rec_frames = 0; self.clock = 0.; self.recording_pending = False; self.rec_path = None

    # --- actions -------------------------------------------------------
    def toast(self, text, secs=1.8): self.toasts.append([text, secs])
    def cycle_theme(self): self.toast('THEME  ' + self.effects.cycle_theme()); self.audio.play('THEME')

    def consume(self, exp):
        """Apply gesture events produced by Experience.update (or the demo showcase)."""
        for ev in exp.events:
            if ev[0] == 'CLAP': self.effects.shockwave(ev[1], ev[2]); self.audio.play('CLAP')

        exp.events = []

    def key(self, ch):
        """Handle a lowercase key character. Returns True when the key belonged to a feature."""
        if ch == 's': self.want_shot = True
        elif ch == 'v': self.toggle_record()
        elif ch == 'h': self.help = not self.help
        else: return False
        return True

    def toggle_record(self):
        if self.writer is not None: return self.stop_record()
        self.recording_pending = True; self.toast('RECORDING', 1.2)

    def stop_record(self):
        if self.writer is not None:
            self.writer.release(); self.writer = None; self.recording_pending = False
            self.toast(f'Saved {self.rec_path.name} ({self.rec_frames} frames)', 2.5)

    # --- per-frame -----------------------------------------------------
    def capture(self, out):
        """Call with the clean rendered frame, before any HUD/overlay is drawn."""
        stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        if self.want_shot:
            self.want_shot = False; self.dir.mkdir(parents=True, exist_ok=True)
            path = self.dir / f'doom_{stamp}.png'
            self.toast(f'Saved {path.name}' if cv2.imwrite(str(path), out) else 'Screenshot failed')
        if self.recording_pending and self.writer is None:
            self.recording_pending = False; self.dir.mkdir(parents=True, exist_ok=True)
            h, w = out.shape[:2]; self.rec_path = self.dir / f'doom_{stamp}.mp4'
            writer = cv2.VideoWriter(str(self.rec_path), cv2.VideoWriter_fourcc(*'mp4v'), 30., (w, h))
            if writer.isOpened(): self.writer = writer; self.rec_frames = 0
            else: writer.release(); self.toast('Recording unavailable on this OpenCV build', 2.5)
        if self.writer is not None: self.writer.write(out); self.rec_frames += 1

    def overlay(self, out, dt):
        self.clock += dt; accent = self.effects.e2
        def text(msg, org, scale=.6, color=accent, th=1):
            cv2.putText(out, msg, org, 0, scale, (0, 0, 0), th+2, cv2.LINE_AA); cv2.putText(out, msg, org, 0, scale, color, th, cv2.LINE_AA)
        h, w = out.shape[:2]
        self.toasts = [[m, ttl-dt] for m, ttl in self.toasts if ttl-dt > 0][-3:]
        for i, (msg, ttl) in enumerate(reversed(self.toasts)):
            size = cv2.getTextSize(msg, 0, .8, 2)[0][0]; text(msg, ((w-size)//2, h-int(h*.08)-i*34), .8, th=2)
        if self.writer is not None and int(self.clock*2) % 2 == 0:
            cv2.circle(out, (w-70, 28), 8, (40, 40, 255), -1, cv2.LINE_AA); text(f'REC {self.rec_frames/30:.0f}s', (w-55, 34), .5, (255, 255, 255))
        if self.help:
            rows = [('CONTROLS', '')] + KEYS + [('', ''), ('GESTURES', '')] + GESTURES
            pw, ph = min(w-20, 560), 26*len(rows)+24; x0, y0 = 14, 14
            shade = out[y0:y0+ph, x0:x0+pw]; out[y0:y0+ph, x0:x0+pw] = (shade*.25).astype(np.uint8)
            for i, (a, b) in enumerate(rows):
                y = y0+30+i*26
                if not b: text(a, (x0+14, y), .55, (255, 255, 255), 1)
                else: text(a, (x0+14, y), .5, accent); text(b, (x0+230, y), .5, (230, 230, 230))
