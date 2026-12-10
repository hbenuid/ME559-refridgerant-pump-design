"""Frames for a 3D video of the whole-pump CFD (calcs/cfd_pump.py): the view of calcs/cfd_pump_view.py (the liquid
cut open and coloured by pressure, the streamlines as tubes coloured by speed, the rotor and vanes turning) played
through every saved moment while the camera circles the pump once.

Run it with ParaView's batch Python, not with uv, after calcs/cfd_pump.py --preview and calcs/cfd_pump_flow.py:
    /Applications/ParaView-6.2.1.app/Contents/bin/pvbatch --force-offscreen-rendering calcs/cfd_pump_video.py

It writes PNG frames to tmp/cfd_pump/video/, FPS frames a second when played, HOLD frames for each saved moment.
To check the look first, render a few frames only: PUMP_VIDEO_FRAMES=0,60,120,180 (frame numbers).
"""

import math
import os

from paraview.simple import GetActiveView, GetAnimationScene, Render, SaveScreenshot, Show, Text

HERE = os.path.dirname(os.path.abspath(__file__))
VIEW_SCRIPT = os.path.join(HERE, "cfd_pump_view.py")
OUT = os.path.abspath(os.path.join(HERE, "..", "tmp", "cfd_pump", "video"))
SIZE = [1920, 1080]
FPS = 25
HOLD = 2                     # video frames per saved moment (1.5° of the rotor's turn each)
RPM = 3600

# the interactive view, built exactly as calcs/cfd_pump_view.py builds it
exec(compile(open(VIEW_SCRIPT).read(), VIEW_SCRIPT, "exec"), {"__file__": VIEW_SCRIPT, "__name__": "__main__"})
view = GetActiveView()
view.ViewSize = SIZE         # render at full size: a small view scaled up draws the text and colour bars huge
scene = GetAnimationScene()
times = [t for t in scene.TimeKeeper.TimestepValues if t > 0]
n_frames = len(times) * HOLD
slower = (n_frames / FPS) / (times[-1] - 0.0)

title = Text(registrationName="title")
title.Text = (f"Whole-pump CFD in OpenFOAM: R-134a liquid at 150 °F, 55 to 150 psig, 3600 RPM shown {slower:,.0f} "
              f"times slower.\nThe first half turn from rest; the liquid is cut open below the port axes.")
shown = Show(title, view)
shown.WindowLocation = "Lower Center"
shown.FontSize = 22
shown.Color = [0.25, 0.25, 0.25]

# circle the pump once about the vertical (Z) axis through the focal point, at the view script's height and distance;
# the focal point is lowered and the view narrowed so the pump fills the frame above the caption
p0 = [a - b for a, b in zip(view.CameraPosition, view.CameraFocalPoint)]
f = list(view.CameraFocalPoint)
f[2] -= 0.019
view.CameraViewAngle = 26
up0 = list(view.CameraViewUp)


def turn_z(v, a):
    c, s = math.cos(a), math.sin(a)
    return [c * v[0] - s * v[1], s * v[0] + c * v[1], v[2]]


only = os.environ.get("PUMP_VIDEO_FRAMES")
frames = [int(s) for s in only.split(",")] if only else range(n_frames)
os.makedirs(OUT, exist_ok=True)
for old in os.listdir(OUT):
    if old.endswith(".png"):
        os.remove(os.path.join(OUT, old))
for i in frames:
    t = times[i // HOLD]
    scene.AnimationTime = t
    a = 2 * math.pi * i / n_frames
    view.CameraFocalPoint = f
    view.CameraPosition = [b + d for b, d in zip(f, turn_z(p0, a))]
    view.CameraViewUp = turn_z(up0, a)
    Render(view)
    SaveScreenshot(os.path.join(OUT, f"frame_{i:04d}.png"), view, ImageResolution=SIZE)
    if i % 20 == 0 or only:
        print(f"  frame {i + 1} of {n_frames}, t {t:.6f} s", flush=True)
print(f"Wrote {n_frames} frames to {OUT} ({n_frames / FPS:.1f} s at {FPS} fps, {slower:,.0f} times slower than real)")
