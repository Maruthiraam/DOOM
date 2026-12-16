import tempfile, unittest
from pathlib import Path
import numpy as np
from modules.effects import Effects, THEMES
from modules.features import Features
from modules.scene import Scene, MODES
from modules.state import Experience
from test_core import hand, lpair


class Silent:
    def __init__(self): self.played = []
    def play(self, name): self.played.append(name)


class FeatureTests(unittest.TestCase):
    def setUp(self):
        self.scene = Scene(); self.fx = Effects('low'); self.audio = Silent()
        self.tmp = tempfile.TemporaryDirectory(); self.feat = Features(self.fx, self.scene, self.audio, self.tmp.name)
        self.frame = np.full((270, 480, 3), 30, np.uint8)
    def tearDown(self): self.scene.close(); self.tmp.cleanup()

    def test_one_hand_pinch_does_not_change_colour(self):
        e=Experience()
        for kind in ('pinch','fist'):
            for _ in range(40):
                e.update([hand([200,200],kind=kind)], .04)
                self.assertEqual(e.events, [])
        self.assertEqual(e.state,'IDLE')
    def test_two_hands_do_not_trigger_one_hand_poses(self):
        e = Experience()
        for _ in range(40): e.update([hand([100, 200], kind='pinch'), hand([400, 200], kind='pinch')], .04); self.assertFalse(any(ev[0] == 'THEME' for ev in e.events))
    def test_themes_render(self):
        e = Experience(); e.manual(480, 270)
        for ti in range(len(THEMES)):
            self.fx.set_theme(ti)
            for mi in range(len(MODES)):
                self.scene.set_mode(mi); out = self.fx.render(self.frame.copy(), [], e, self.scene, 1., .033, False)
                self.assertEqual(out.shape, self.frame.shape)
        self.assertEqual(self.scene.set_mode('throne'), 'THRONE'); self.assertEqual(self.fx.set_theme('crimson'), 'CRIMSON')
    def test_shockwave_flash_shake_and_lightning_render(self):
        e = Experience(); e.state = 'MAGIC'; e.circle_fade = 1.; hands = lpair(140)
        self.fx.shockwave(np.array([240., 135.]), 1.)
        out = self.fx.render(self.frame.copy(), hands, e, self.scene, 1., .033, False)
        self.assertGreater(out.mean(), self.frame.mean())
        for _ in range(60): self.fx.render(self.frame.copy(), hands, e, self.scene, 1., .033, False)
        self.assertEqual(self.fx.waves, []); self.assertLess(self.fx.shake, .4)
    def test_consume_applies_events_and_plays_sound(self):
        e = Experience(); e.events = [('CLAP', np.array([10., 10.]), 1.), ('THEME',), ('SCENE',)]
        self.feat.consume(e); self.assertEqual(self.audio.played, ['CLAP']); self.assertEqual((self.fx.theme, self.scene.mode), (0, 0)); self.assertEqual(e.events, [])
    def test_keys_toasts_help_and_screenshot(self):
        self.assertFalse(self.feat.key('t')); self.assertTrue(self.feat.key('h'))
        self.assertFalse(self.feat.key('n'))
        self.assertFalse(self.feat.key('z')); self.feat.key('s')
        out = self.frame.copy(); self.feat.capture(out); self.feat.overlay(out, .03)
        shots = list(Path(self.tmp.name).glob('*.png')); self.assertEqual(len(shots), 1); self.assertGreater(out.std(), 0)
    def test_recording_writes_a_file(self):
        self.feat.key('v'); out = self.frame.copy()
        for _ in range(5): self.feat.capture(out); self.feat.overlay(out, .03)
        if self.feat.writer is None: self.skipTest('mp4 writer unavailable in this OpenCV build')
        self.feat.key('v'); files = list(Path(self.tmp.name).glob('*.mp4')); self.assertEqual(len(files), 1); self.assertGreater(files[0].stat().st_size, 0)

if __name__ == '__main__': unittest.main()
