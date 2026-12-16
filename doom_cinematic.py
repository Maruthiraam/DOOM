"""Borderless fullscreen front end for DOOM_Fixed.zip (Ubuntu/Windows)."""
import os
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
import time
import cv2
from modules.tracking import Tracker
from modules.state import Experience
from modules.scene import Scene
from modules.effects import Effects
from modules.audio import Audio
from modules.features import Features


def crop_to_screen(frame, width, height):
    h, w = frame.shape[:2]
    if w * height > h * width:
        n = max(1, round(h * width / height))
        x = (w - n) // 2
        return frame[:, x:x+n].copy()
    n = max(1, round(w * height / width))
    y = (h - n) // 2
    return frame[y:y+n, :].copy()


def main(args=None):
    import pygame
    if args is None:
        from main import arguments
        args = arguments()
        if args.download_model or args.preview:
            from main import main as standard_main
            return standard_main()
    from main import demo_frame, debug_view
    pygame.display.init()
    cap = tracker = scene = audio = features = None
    try:
        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        pygame.mouse.set_visible(False)
        sw, sh = screen.get_size()
        screen.fill((0, 0, 0))
        pygame.display.flip()
        if not args.demo:
            cap = cv2.VideoCapture(args.camera)
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, args.width)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, args.height)
            if not cap.isOpened():
                raise RuntimeError('Cannot open webcam. Try --camera 1.')
            tracker = Tracker(low_light=not args.no_low_light)
        scene = Scene()
        exp = Experience(not args.free_aspect, scene.aspect)
        effects = Effects(args.quality); effects.set_theme('SANCTUM'); scene.set_mode(args.scene)
        audio = Audio(not args.no_audio)
        features = Features(effects, scene, audio)
        start = last = time.monotonic()
        clock = pygame.time.Clock()
        misses = 0
        debug = args.debug
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_q, pygame.K_ESCAPE):
                        running = False
                    elif event.key == pygame.K_r:
                        scene.set_mode('THRONE'); exp.reset(); effects.particles.clear()
                    elif event.key == pygame.K_p:
                        if 'frame' in locals():
                            scene.set_mode('THRONE')
                            exp.manual(frame.shape[1], frame.shape[0])
                    elif event.key == pygame.K_m:
                        audio.toggle()
                    elif event.key == pygame.K_d:
                        debug = not debug
                    elif event.key < 256:
                        features.key(chr(event.key).lower())
            if not running:
                break
            now = time.monotonic()
            dt = min(max(now-last, .001), .1)
            last = now
            if args.demo:
                w = args.width
                h = max(1, round(w * sh / sw))
                frame, hands = demo_frame(w, h, now-start, exp)
            else:
                ok, raw = cap.read()
                if not ok:
                    misses += 1
                    if misses > 30:
                        raise RuntimeError('Webcam stopped returning frames.')
                    clock.tick(30)
                    continue
                misses = 0
                frame = crop_to_screen(cv2.flip(raw, 1), sw, sh)
                hands = tracker.update(frame, dt)
                before = exp.state
                exp.update(hands, dt, (frame.shape[1], frame.shape[0]))
                if before != exp.state:
                    audio.transition(exp.state)
            features.consume(exp)
            out = effects.render(frame, hands if args.demo else tracker.render_hands, exp, scene, now-start, dt,
                                 not args.no_occlusion and not args.demo)
            features.capture(out)
            if debug:
                debug_view(out, hands, exp, clock.get_fps())
            if debug or features.help:
                features.overlay(out, dt)
            else:
                features.toasts.clear()
            rgb = cv2.cvtColor(out, cv2.COLOR_BGR2RGB)
            surface = pygame.surfarray.make_surface(rgb.swapaxes(0, 1))
            screen.blit(pygame.transform.smoothscale(surface, screen.get_size()), (0, 0))
            pygame.display.flip()
            clock.tick(30)
    finally:
        if features is not None: features.stop_record()
        if cap is not None: cap.release()
        if tracker is not None: tracker.close()
        if scene is not None: scene.close()
        if audio is not None: audio.close()
        pygame.quit()

if __name__ == '__main__':
    main()
