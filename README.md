<div align="center">

# DOOM · MYSTIC PORTAL AR

### THE SANCTUM MEETS LATVERIA

**Doctor Strange's gestures. Doctor Doom's throne. Computer vision behind the sorcery.**

![Python](https://img.shields.io/badge/PYTHON-183C2C?style=for-the-badge&logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OPENCV-C19136?style=for-the-badge&logo=opencv&logoColor=black)
![MediaPipe](https://img.shields.io/badge/MEDIAPIPE-8F2837?style=for-the-badge&logo=mediapipe&logoColor=white)
![Pygame](https://img.shields.io/badge/PYGAME-183C2C?style=for-the-badge)

<img src="preview.png" alt="Synthetic preview of the rotated Doom throne portal" width="85%">

*Hand Rotation Edition · A fan-inspired augmented reality computer vision experiment.*

</div>

## 🟠 The mission — open a portal to Latveria

Imagine standing in the Sanctum Sanctorum and opening a window to Doctor Doom's throne room with nothing but your hands. This project turns that idea into a real-time webcam application. It tracks two hands, recognizes deliberate gestures, summons glowing magic circles and opens a movable, scalable, rotating movie portal. No pinch gesture, gloves or additional sensors are required.

The magic is procedural graphics, geometry and a computer vision state machine — not a prerecorded effect layered onto a video of your hands.

## 🖐️ The spellbook

| Spell | Your gesture | What the engine actually does |
|---|---|---|
| **Sparks of the Sanctum** | Wave your hands | Motion-driven particles follow the tracked palms. |
| **Crimson bands** | Cross your wrists briefly | Enters MAGIC mode and draws rotating golden glyphs on the palms. |
| **Gateway to Latveria** | Form opposing L shapes, or separate two open palms after crossing wrists | Summons the rectangular portal and reveals Doom's looping throne scene. |
| **Expand the gateway** | Spread your hands | Absolute palm-to-palm distance controls the portal size; horizontal spread drives fullscreen. |
| **Rotate the gateway** | Raise one hand and lower the other | Calculates the angle of the palm axis and rotates the portal smoothly. |
| **Hold the spell** | Move one hand out of view | Freezes the last portal geometry; both hands restore control. |
| **Seal the gateway** | Form two fists | The portal shrinks, fades and returns to IDLE. |

## ⚙️ Architecture — the arcane engine

```mermaid
flowchart TD
    CAM["Webcam · the Eye of Agamotto"] --> FRAME["OpenCV · mirror / crop frame"]
    FRAME --> LOW["Detector-only low-light enhancement"]
    LOW --> MP["MediaPipe · 21 landmarks per hand"]
    MP --> TRACK["Identity matching + temporal smoothing"]
    TRACK --> GEST["Gesture recognition · wrist cross, L-shape, palms, fists"]
    GEST --> FSM["Experience · gesture state machine"]
    TRACK --> GEO["Portal geometry · center, width, height, angle"]
    FSM --> GEO
    GEO --> RENDER["OpenCV compositor · warp, mask, glow"]
    FRAME --> RENDER
    TRACK --> RENDER
    ASSET["Latverian throne · looping MP4 / still / procedural fallback"] --> RENDER
    RENDER --> VIEW["Fullscreen Pygame / OpenCV window"]
    RENDER --> CAP["Optional screenshot / local recording"]
    FSM --> AUDIO["Audio / transition feedback"]

    classDef mystic fill:#332215,stroke:#E3AC4D,color:#FFF4D5,stroke-width:2px;
    classDef tech fill:#143A2B,stroke:#4CDA88,color:#E6FFF0,stroke-width:2px;
    classDef doom fill:#311D27,stroke:#E54B59,color:#FFE6E8,stroke-width:2px;
    class CAM,LOW,MP,TRACK tech;
    class GEST,FSM,GEO mystic;
    class ASSET,RENDER,VIEW doom;
```

### Behind the sorcery

| MCU-inspired role | Actual implementation |
|---|---|
| **Eye of Agamotto** — perception | `modules/tracking.py`: MediaPipe Hand Landmarker detects up to two hands. OpenCV mirrors the camera and preprocesses a separate detector frame. |
| **Book of Vishanti** — spell detection | `modules/gestures.py`: landmark geometry and pose rules identify crossed wrists, opposing L shapes, open palms and fists. |
| **Sorcerer's discipline** — spell timing | `modules/state.py`: time-based gesture holds and an explicit state machine prevent transient poses from immediately opening or closing the portal. |
| **Sling Ring geometry** — portal manipulation | `modules/portal.py`: palm midpoint, Euclidean distance and orientation produce a smooth, aspect-preserving rotated rectangle. |
| **Latverian gateway** — image synthesis | `modules/effects.py` and `modules/scene.py`: perspective warping, masks, particle trails, magical glyphs, approximate hand occlusion and looping scene playback. |
| **The Sanctum display** — presentation | `main.py` provides the OpenCV interface; `doom_cinematic.py` provides a borderless Pygame fullscreen interface. |

## 🔮 Spell sequence — from sparks to a full-screen portal

```mermaid
flowchart TD
    IDLE["IDLE · webcam + hand-wave sparks"]
    MAGIC["MAGIC · glowing palm rings"]
    OPENING["OPENING · portal reveal animates"]
    ACTIVE["ACTIVE · resize, rotate and move portal"]
    LOCKED["LOCKED · retain last portal geometry"]
    CLOSING["CLOSING · shrink and fade"]
    IDLE -->|Cross wrists for 0.12 s| MAGIC
    IDLE -->|Hold opposing L shapes| OPENING
    MAGIC -->|Separate open palms or L shapes| OPENING
    OPENING -->|Reveal completes| ACTIVE
    ACTIVE -->|One hand lost| LOCKED
    LOCKED -->|Both hands detected again| ACTIVE
    OPENING -->|Both fists held| CLOSING
    ACTIVE -->|Both fists held| CLOSING
    LOCKED -->|Both fists held| CLOSING
    CLOSING -->|Reveal reaches zero| IDLE
    ACTIVE -->|Horizontal spread reaches 72%| FULL["Fullscreen presentation · tracking continues"]
    FULL -->|Bring hands closer| ACTIVE

    classDef green fill:#16372A,stroke:#4BDC79,color:#E8FFF0,stroke-width:2px;
    classDef gold fill:#382B18,stroke:#D9A445,color:#FFF2D0,stroke-width:2px;
    classDef red fill:#371C22,stroke:#E34B55,color:#FFE4E5,stroke-width:2px;
    class IDLE,ACTIVE,LOCKED green;
    class MAGIC,OPENING,FULL gold;
    class CLOSING red;
```

Fullscreen is a presentation blend within the active experience, not a separate internal state. At full expansion the camera view and magic overlays disappear; hand tracking continues so moving both hands closer brings them back. The movie is center-cropped rather than stretched.

## 🟢 The mathematics of magic

Let the palm centers in camera pixels be `A = (Ax, Ay)` and `B = (Bx, By)`.

| Quantity | Computation | Visual meaning |
|---|---|---|
| Midpoint | `M = (A + B) / 2` | Portal follows the center between both hands. |
| Distance | `d = sqrt((Bx-Ax)^2 + (By-Ay)^2)` | Absolute distance drives floating portal width. |
| Angle | `theta = atan2(By-Ay, Bx-Ax)` | Portal tilts with the line between palms. |
| Horizontal spread | `s = abs(Bx-Ax) / camera_width` | Controls the transition to fullscreen. |

The renderer clamps the geometry to the viewport, preserves scene proportions, smooths size/position/angle over time, and warps the source video into the portal's four corners with an OpenCV perspective transform. Swapping the tracked identities does not flip the sheet; angles are treated as an axis modulo 180 degrees.

**Default tuning (`config.py`):** a small floating sheet begins around 18% of camera width, fullscreen blending starts at 48% horizontal spread and reaches full expansion at 72%. Change `SMALL_SHEET_WIDTH`, `SMALL_SPREAD`, `FULLSCREEN_START` and `FULLSCREEN_SPREAD` to tune the response.

### Low-light spell casting

Automatic gamma correction, luminance denoising and local contrast enhancement are applied to MediaPipe's input only; the viewer still sees the original mirrored camera feed. Low-light detection/presence/tracking thresholds default to `0.35 / 0.35 / 0.40`. Last-known palm positions persist for up to 150 ms **for rendering only**, not gesture decisions. In near-total darkness or heavy occlusion, use a small diffuse light on your hands. Use `--no-low-light` to restore standard detector preprocessing and thresholds.

## 🚀 Enter the Sanctum

### Linux (Ubuntu 22.04)

```bash
git clone https://github.com/Maruthiraam/DOOM.git
cd DOOM
bash setup_linux.sh
bash run_linux.sh
```

Existing virtual environment:

```bash
.venv/bin/python main.py --fullscreen
```

### Windows

```bat
git clone https://github.com/Maruthiraam/DOOM.git
cd DOOM
setup_windows.bat
run_windows.bat
```

Use **64-bit Python 3.10 or 3.11** (the Windows setup script targets 3.11). First setup needs internet to install dependencies and download the official MediaPipe Hand Landmarker model. Afterwards, the live rendering and hand tracking run locally. A webcam is needed for live gestures. If the default camera is unavailable, try `--camera 1`.

### Preview without a webcam

```bash
python main.py --demo
python main.py --preview preview.png
```

The synthetic preview illustrates rendering and geometry. It is **not** a measurement of real webcam tracking accuracy.

## 🎛️ Control console

| Key | Action |
|---|---|
| `P` | Summon the portal directly |
| `R` | Reset the experience |
| `M` | Mute / unmute audio |
| `D` | Toggle debug landmarks and state |
| `S` | Save a local screenshot |
| `V` | Start / stop local video capture |
| `H` | Show / hide help |
| `Q` / `Esc` | Exit |

## 🧪 The Latverian laboratory

```bash
python -m unittest discover -s tests
```

The repository includes 12 synthetic regression test files covering landmark geometry, gesture transitions, resizing, rotation, fullscreen blending, low-light preprocessing, persistent rings and output behavior. Run the tests after the dependency setup. Physical webcam accuracy and performance depend on camera quality, lighting and machine specifications.

## 📁 Project files

```text
DOOM/
├── main.py                  # Application and synthetic preview
├── doom_cinematic.py        # Fullscreen presentation loop
├── config.py                # Gesture thresholds and portal settings
├── modules/
│   ├── tracking.py          # MediaPipe hand tracking
│   ├── lowlight.py          # Detection preprocessing
│   ├── gestures.py          # Pose interpretation
│   ├── state.py             # Experience state machine
│   ├── portal.py            # Portal geometry and smoothing
│   ├── effects.py           # Magical effects and composition
│   ├── scene.py             # Media playback and fallback artwork
│   ├── audio.py             # Sound feedback
│   └── features.py          # Local capture, help and controls
├── assets/                  # Throne image and looping clip
├── tests/                   # Synthetic regression tests
├── tools/                   # Scene clip generation utility
└── requirements.txt         # Pinned Python dependencies
```

The included looping MP4 is a motion-enhanced still derived from a reference image, **not official movie footage**. Replace `assets/doom_throne.mp4` with your own compatible, licensed clip if desired. The project is an unofficial fan-inspired computer vision experiment; Marvel characters and names belong to their respective rights holders.

<div align="center">

**Built by [Hare Shri Raam](https://github.com/Maruthiraam) · CSE · Computer Vision · Robotics**

</div>
