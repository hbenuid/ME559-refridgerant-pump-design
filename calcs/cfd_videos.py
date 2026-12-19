"""Frames for videos of the pump's CFD in ParaView, in several looks, for the presentation.

Each look is drawn from the saved results of one of the three CFD runs, so run those first:

- pockets: the seven vane pockets over one settled turn, coloured by pressure, seen from the front with the front
  kidney port taken away (calcs/cfd_vanes.py, stage 1: half the pump's length, mirrored here to show it whole). The
  pressure scale runs 40-170 psig; red shows a pocket above it, yellow one below it.
- particles: the liquid carried through the passages and round the can loop as short streaks, at its own speed, in
  a see-through pump, the camera on a slow arc round the front (calcs/cfd_ports.py: steady flow, no vanes).
- front: pressure on a cut through the middle of the rotor as the vanes turn (calcs/cfd_pump.py --preview).
- glow: the streamlines of the whole-pump run lit up on a dark background, the camera sweeping round
  (calcs/cfd_pump.py --preview, then calcs/cfd_pump_flow.py).
- sweep: a cut across the shaft, coloured by pressure, travelling from the front cover to the can and back while the
  vanes turn (calcs/cfd_pump.py --preview).

The whole-pump run is only the first half turn from rest, so the front, glow and sweep looks show the pump starting
up, not running steadily; their captions say so.

Run each look with ParaView's batch Python, not with uv:
    /Applications/ParaView-6.2.1.app/Contents/bin/pvbatch --force-offscreen-rendering calcs/cfd_videos.py <look>

It writes PNG frames to tmp/cfd_videos/<look>/; calcs/frames_to_mp4.py makes them a video. To check the look first,
render a few frames only: CFD_VIDEO_FRAMES=0,100,200 (frame numbers).
"""

import math
import os
import sys

import numpy as np
from paraview import servermanager
from paraview.simple import (Calculator, Clip, ColorBy, Disk, ExtractBlock, GetActiveViewOrCreate,
                             GetAnimationScene, GetColorTransferFunction, GetScalarBar, MergeBlocks, OpenFOAMReader,
                             PVDReader, AxisAlignedReflect, Render, SaveScreenshot, Show, Slice, StreamTracerWithCustomSource,
                             Text, Transform, TrivialProducer, Tube, _DisableFirstRenderCameraReset)
from vtkmodules.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.abspath(os.path.join(HERE, "..", "tmp"))
SIZE = [1920, 1080]
FPS = 25
RPM = 3600
PSI = 6894.757               # Pa
ATM = 14.696                 # psi
FT = 0.3048                  # m
IN = 0.0254                  # m
STUB_IN = 4.45               # in: how far along X to show either side, the port faces plus 0.9 in of pipe
WALLS = ("housing", "frontCover", "endPlates", "camRing", "can", "ring")

INK = [0.10, 0.10, 0.10]
INK2 = [0.35, 0.35, 0.35]
DARK_PART = [0.29, 0.31, 0.33]
LIGHT_PART = [0.70, 0.72, 0.75]
BLUES = [(0.0, (0.80, 0.89, 0.99)), (0.5, (0.14, 0.49, 0.88)), (1.0, (0.05, 0.24, 0.49))]   # light low, dark high
ORANGES = [0.5, 0.97, 0.66, 0.47, 5.0, 0.96, 0.45, 0.19, 100.0, 0.56, 0.22, 0.05]            # log speed, ft/s
EMBERS = [0.5, 0.26, 0.04, 0.41, 2.0, 0.58, 0.15, 0.40, 8.0, 0.89, 0.35, 0.20, 30.0, 0.99, 0.65, 0.04,
          100.0, 0.99, 0.99, 0.75]                                                           # the same, on dark
ABOVE = [0.80, 0.15, 0.13]   # pressure above the scale: the squeezed pocket
BELOW = [0.98, 0.78, 0.20]   # pressure below the scale: a pocket pulled towards vacuum


# ---------- pieces ----------

def new_view(dark=False):
    view = GetActiveViewOrCreate("RenderView")
    view.ViewSize = SIZE         # render at full size: a small view scaled up draws the text and colour bars huge
    view.UseColorPaletteForBackground = 0
    view.Background = [0.04, 0.06, 0.10] if dark else [1.0, 1.0, 1.0]
    view.OrientationAxesVisibility = 0
    return view


def caption(view, text, dark=False):
    c = Text(registrationName="caption")
    c.Text = text
    shown = Show(c, view)
    shown.WindowLocation = "Lower Center"
    shown.FontSize = 22
    shown.Color = [0.85, 0.87, 0.90] if dark else [0.25, 0.25, 0.25]


def label(view, text, x, y, size=26, dark=False):
    """Text at a fixed place on the screen (0-1 from the lower left)."""
    t = Text(registrationName=text)
    t.Text = text
    shown = Show(t, view)
    shown.WindowLocation = "Any Location"
    shown.Position = [x, y]
    shown.FontSize = size
    shown.Color = [0.90, 0.92, 0.95] if dark else INK


def label_3d(view, text, at_in, size=26, dark=False):
    """Text pinned to a point in the model (inches), so it moves with the model when the camera does."""
    t = Text(registrationName=text)
    t.Text = text
    shown = Show(t, view)
    shown.TextPropMode = "Billboard 3D Text"
    shown.BillboardPosition = [v * IN for v in at_in]
    shown.FontSize = size
    shown.Color = [0.90, 0.92, 0.95] if dark else INK


def foam(case, patches, arrays=("p", "U")):
    r = OpenFOAMReader(registrationName=os.path.basename(os.path.dirname(case)), FileName=case)
    r.MeshRegions = ["internalMesh"] + [f"patch/{p}" for p in patches]
    r.CellArrays = list(arrays)
    r.UpdatePipelineInformation()
    return r


def patch(reader, names, name):
    return ExtractBlock(registrationName=name, Input=reader, Selectors=[f"/Root/boundary/{p}" for p in names])


def liquid(reader):
    """The liquid with pressure in psig and speed in ft/s."""
    s = ExtractBlock(registrationName="liquid", Input=reader, Selectors=["/Root/internalMesh"])
    s = Calculator(registrationName="pressure", Input=s, AttributeType="Cell Data",
                   ResultArrayName="pressure_psig", Function=f"p/{PSI}-{ATM}")
    return Calculator(registrationName="speed", Input=s, AttributeType="Cell Data",
                      ResultArrayName="speed_ft_s", Function=f"mag(U)/{FT}")


def clip(source, normal, origin_in=(0.0, 0.0, 0.0), name=None):
    """What lies behind the plane, against its normal (origin in inches)."""
    c = Clip(registrationName=name or f"clip {normal} {origin_in}", Input=source)
    c.ClipType = "Plane"
    c.ClipType.Origin = [v * IN for v in origin_in]
    c.ClipType.Normal = list(normal)
    c.Invert = 1
    return c


def x_window(source, name):
    """No more pipe than STUB_IN either side."""
    return clip(clip(source, (-1, 0, 0), (-STUB_IN, 0, 0)), (1, 0, 0), (STUB_IN, 0, 0), name)


def solid(source, view, colour, opacity=1.0):
    shown = Show(source, view)
    try:
        ColorBy(shown, None)
    except RuntimeError:                # a plain source with no arrays: nothing to turn off
        pass
    shown.DiffuseColor = shown.AmbientColor = colour
    shown.Opacity = opacity
    shown.Specular = 0.15
    return shown


def pressure_colours(shown, view, title_at=None):
    ColorBy(shown, ("CELLS", "pressure_psig"))
    lut = GetColorTransferFunction("pressure_psig")
    lut.AutomaticRescaleRangeMode = "Never"
    lut.RGBPoints = [v for x, rgb in BLUES for v in (40.0 + x * 130.0, *rgb)]
    lut.UseAboveRangeColor = 1
    lut.AboveRangeColor = ABOVE
    lut.UseBelowRangeColor = 1
    lut.BelowRangeColor = BELOW
    bar = GetScalarBar(lut, view)
    bar.Title = "Pressure, psig"
    bar.ComponentTitle = ""
    bar.TitleColor = bar.LabelColor = INK
    bar.UseCustomLabels = 1
    bar.CustomLabels = [55.0, 100.0, 150.0]
    bar.AddRangeLabels = 0
    bar.LabelFormat = "%.0f"
    bar.TitleFontSize = bar.LabelFontSize = 20
    if title_at:
        bar.WindowLocation = title_at
    shown.SetScalarBarVisibility(view, True)
    # the bar's end caps show the two colours for beyond its range; a key under it names them
    for text, colour, y in (("red: over 170 psig", ABOVE, 0.64), ("yellow: under 40 psig", BELOW, 0.605)):
        t = Text(registrationName=text)
        t.Text = text
        k = Show(t, view)
        k.WindowLocation = "Any Location"
        k.Position = [0.855, y]
        k.FontSize = 20
        k.Color = colour


def speed_colours(shown, view, dark=False, location="Upper Right Corner"):
    ColorBy(shown, ("POINTS", "speed_ft_s"))
    lut = GetColorTransferFunction("speed_ft_s")
    lut.AutomaticRescaleRangeMode = "Never"
    lut.UseLogScale = 1
    lut.RGBPoints = EMBERS if dark else ORANGES
    lut.AutomaticRescaleRangeMode = "Never"     # again, once coloured: colouring rescales it to the data
    lut.UseLogScale = 1
    bar = GetScalarBar(lut, view)
    bar.Title = "Speed, ft/s"
    bar.ComponentTitle = ""
    bar.TitleColor = bar.LabelColor = [0.90, 0.92, 0.95] if dark else INK
    bar.UseCustomLabels = 1
    bar.CustomLabels = [1.0, 3.0, 10.0, 30.0, 100.0]
    bar.AddRangeLabels = 0
    bar.LabelFormat = "%.0f"
    bar.TitleFontSize = bar.LabelFontSize = 20
    bar.WindowLocation = location
    shown.SetScalarBarVisibility(view, True)


def camera(view, focal_in, direction, distance_in, angle=30.0, up=(0, 0, 1)):
    d = np.asarray(direction, float)
    d /= np.linalg.norm(d)
    f = np.asarray(focal_in, float) * IN
    view.CameraFocalPoint = list(f)
    view.CameraPosition = list(f + d * distance_in * IN)
    view.CameraViewUp = list(up)
    view.CameraViewAngle = angle


def turn_z(v, a):
    c, s = math.cos(a), math.sin(a)
    return [c * v[0] - s * v[1], s * v[0] + c * v[1], v[2]]


def ease(u):
    """0 to 1, starting and ending gently."""
    return 0.5 - 0.5 * math.cos(math.pi * u)


def mirror(source, name):
    """The source and its mirror image about the plane at its lowest Y (the rotor's mid-plane, in stage 1)."""
    m = AxisAlignedReflect(registrationName=name, Input=source)
    m.PlaneMode = "Y Min"
    m.CopyInput = 1
    return m


def saved_times(reader, drop_first=False, drop_last=False):
    times = list(reader.TimestepValues)
    return times[1 if drop_first else 0:len(times) - (1 if drop_last else 0)]


# ---------- looks ----------

def look_pockets():
    """Stage 1 of the moving-vane CFD: one settled turn of the pockets, mirrored to the pump's full length."""
    view = new_view()
    r = foam(os.path.join(TMP, "cfd_vanes", "case.foam"), ("rotor", "vanes", "ring"))
    times = saved_times(r, drop_last=True)          # the last is the first a turn on: drop it, so the video loops
    # the half-length model, mirrored about the rotor's mid-plane (Y = 0); the front kidney port taken away, so the
    # pockets' front faces show
    whole = mirror(MergeBlocks(Input=liquid(r)), "whole length")
    pockets = clip(whole, (0, -1, 0), (0, -0.29, 0), "pockets and rear ports")
    pressure_colours(Show(pockets, view), view, "Upper Right Corner")
    # only the liquid and the vanes solid: the rotor is a faint see-through drum, so the kidney ports behind show
    solid(mirror(MergeBlocks(Input=patch(r, ("vanes",), "v")), "vanes"), view, DARK_PART)
    solid(mirror(MergeBlocks(Input=patch(r, ("rotor",), "rot")), "rotor"), view, LIGHT_PART, 0.25)
    camera(view, (0.0, 0.0, -0.05), (-0.18, -1.0, 0.32), 10.0, angle=26)
    label(view, "Inlet port\n55 psig", 0.19, 0.45)
    label(view, "Outlet port\n150 psig", 0.73, 0.45)
    label(view, "Top: each pocket\nsealed in turn", 0.43, 0.90)
    hold = 2
    slower = (len(times) * hold / FPS) / (times[-1] - times[0] + (times[1] - times[0]))
    caption(view, f"Moving-vane CFD in OpenFOAM: the seven pockets over one turn, 3600 RPM shown {slower:,.0f} times "
                  f"slower. R-134a liquid at 150 °F.\nPockets and kidney ports only, no leakage past the vanes; half "
                  f"the length was modelled and is mirrored here.")
    scene = GetAnimationScene()
    scene.UpdateAnimationUsingDataTimeSteps()

    def frame(i):
        scene.AnimationTime = times[i // hold]
    return view, len(times) * hold, frame


def ports_streaks(reader):
    """Streamlines of the steady port CFD from the same seeds as calcs/cfd_ports.py: across the inlet pipe 0.9 in
    outside the port face, and just inside the outlet slots. Returns each as (time in s, points in m, speed in ft/s)."""
    fluid = MergeBlocks(registrationName="liquid, merged", Input=liquid(reader))
    r_port, face_x = 1.547 / 2, STUB_IN - 0.9
    rr, tt = np.meshgrid(np.sqrt(np.linspace(0.02, 0.9, 8)) * r_port, np.linspace(0, 2 * np.pi, 32, endpoint=False))
    inlet = np.column_stack([np.full(rr.size, -(face_x + 0.9)), (rr * np.sin(tt)).ravel(), (rr * np.cos(tt)).ravel()])
    ports = servermanager.Fetch(MergeBlocks(Input=patch(reader, ("outletPorts",), "outlet ports")))
    c = np.array([ports.GetCell(i).GetBounds() for i in range(ports.GetNumberOfCells())])
    c = np.column_stack([(c[:, 0] + c[:, 1]) / 2, (c[:, 2] + c[:, 3]) / 2, (c[:, 4] + c[:, 5]) / 2]) / IN
    c = c[:: max(1, len(c) // 250)].copy()
    c[:, 1] += np.where(c[:, 1] < 0, -0.03, 0.03)          # into the slot, away from the plug face
    seeds = points_data(np.vstack([inlet, c]) * IN)
    src = TrivialProducer(registrationName="seeds")
    src.GetClientSideObject().SetOutput(seeds)
    tracer = StreamTracerWithCustomSource(registrationName="streamlines", Input=fluid, SeedSource=src)
    tracer.Vectors = ["CELLS", "U"]
    tracer.IntegrationDirection = "FORWARD"
    tracer.CellLocator = "StaticCellLocator"     # finds the cell each step is in: snappy's polyhedra need it
    tracer.MaximumStreamlineLength = 5.0
    tracer.MaximumSteps = 20000
    tracer.TerminalSpeed = 1e-5
    lines = servermanager.Fetch(tracer)
    t = vtk_to_numpy(lines.GetPointData().GetArray("IntegrationTime"))
    u = vtk_to_numpy(lines.GetPointData().GetArray("U"))
    pts = vtk_to_numpy(lines.GetPoints().GetData())
    off = vtk_to_numpy(lines.GetLines().GetOffsetsArray())
    conn = vtk_to_numpy(lines.GetLines().GetConnectivityArray())
    out = []
    for a, b in zip(off[:-1], off[1:]):
        ids = conn[a:b]
        if len(ids) > 2 and t[ids][-1] > 0.002:
            out.append((t[ids], pts[ids], np.linalg.norm(u[ids], axis=1) / FT))
    print(f"  {len(out)} streamlines from {seeds.GetNumberOfPoints()} seeds")
    return tracer, out


def points_data(xyz):
    pd = vtkPolyData()
    p = vtkPoints()
    p.SetData(numpy_to_vtk(np.ascontiguousarray(xyz, dtype=float), deep=True))
    pd.SetPoints(p)
    return pd


def streaks(paths, offsets, phase, gap, tail, n=6):
    """Short streaks carried along the streamlines: on each, one every gap seconds of travel, each tail seconds long,
    at a point in the loop (phase 0-1)."""
    xyz, speed = [], []
    for (t, p, v), off in zip(paths, offsets):
        head = ((phase + off) % 1 + np.arange(int(t[-1] / gap) + 1)) * gap
        head = head[(head >= tail) & (head <= t[-1])]
        if not len(head):
            continue
        when = head[:, None] - tail * np.linspace(1.0, 0.0, n)[None, :]
        xyz.append(np.stack([np.interp(when, t, p[:, j]) for j in range(3)], axis=-1).reshape(-1, 3))
        speed.append(np.interp(when, t, v).ravel())
    xyz, speed = np.vstack(xyz), np.concatenate(speed)
    keep = np.repeat(np.abs(xyz[n - 1::n, 0]) <= STUB_IN * IN, n)      # by the head: no streaks out in the pipes
    xyz, speed = xyz[keep], speed[keep]
    m = len(xyz) // n
    pd = points_data(xyz)
    cells = vtkCellArray()
    cells.SetData(numpy_to_vtkIdTypeArray(np.arange(m + 1, dtype=np.int64) * n, deep=True),
                  numpy_to_vtkIdTypeArray(np.arange(m * n, dtype=np.int64), deep=True))
    pd.SetLines(cells)
    s = numpy_to_vtk(np.ascontiguousarray(speed), deep=True)
    s.SetName("speed_ft_s")
    pd.GetPointData().AddArray(s)
    return pd


def look_particles():
    """The steady port CFD: streaks of liquid through a see-through pump, the camera on a slow arc round it."""
    view = new_view()
    r = foam(os.path.join(TMP, "cfd_ports", "case.foam"),
             ("housing", "frontCover", "endPlates", "camRing", "can", "bushings", "rotating", "outletPorts",
              "inletPorts", "plugWall", "inletPipe", "outletPipe"))
    tracer, paths = ports_streaks(r)
    solid(x_window(tracer, "paths"), view, [0.55, 0.70, 0.90], 0.25)       # the paths, faint
    walls = x_window(patch(r, ("housing", "frontCover", "endPlates", "camRing", "can", "bushings", "inletPipe",
                               "outletPipe"), "walls"), "walls, short pipes")
    solid(walls, view, LIGHT_PART, 0.18)
    solid(patch(r, ("rotating",), "shaft and hub"), view, DARK_PART)
    solid(patch(r, ("plugWall", "inletPorts", "outletPorts"), "pumping element"), view, [0.45, 0.48, 0.52], 0.6)
    gap, tail, slower = 0.008, 0.0022, 240.0       # s between streaks and of each tail, real time; slowed down
    period = int(round(gap * slower * FPS))        # frames for one streak to reach the next one's place: the loop
    n_frames = period * 6
    offsets = np.random.default_rng(0).random(len(paths))
    src = TrivialProducer(registrationName="streaks")
    src.GetClientSideObject().SetOutput(streaks(paths, offsets, 0.0, gap, tail))
    shown = Show(src, view)
    shown.RenderLinesAsTubes = 1
    shown.LineWidth = 3.0
    speed_colours(shown, view)
    label_3d(view, "Inlet, 55 psig", (-4.4, 0.0, 1.5))
    label_3d(view, "Outlet, 150 psig", (4.4, 0.0, 1.5))
    label_3d(view, "Can space", (0.0, 3.0, 1.9))
    caption(view, f"CFD of the port passages in OpenFOAM: R-134a liquid at 150 °F carried through the pump at its own "
                  f"speed, {slower:.0f} times slower than real.\nSteady flow at the swept 11.75 GPM; the vanes aren't "
                  f"modelled. Part of the flow goes round through the can space, behind the pump.")
    camera(view, (0.0, 0.9, -0.2), (-0.15, -1.0, 0.65), 19.0, angle=30)
    p0 = [a - b for a, b in zip(view.CameraPosition, view.CameraFocalPoint)]
    f = list(view.CameraFocalPoint)

    def frame(i):
        src.GetClientSideObject().SetOutput(streaks(paths, offsets, (i % period) / period, gap, tail))
        src.MarkModified(src)
        a = math.radians(-45 + 90 * ease(i / (n_frames - 1)))        # a slow arc round the front
        view.CameraFocalPoint = f
        view.CameraPosition = [b + d for b, d in zip(f, turn_z(p0, a))]
        view.CameraViewUp = [0, 0, 1]
    return view, n_frames, frame


def pump_case(extra=()):
    return foam(os.path.join(TMP, "cfd_pump", "case.foam"), ("rotor", "vanes") + WALLS + tuple(extra))


def pump_caption(slower, what):
    return (f"Whole-pump CFD in OpenFOAM: {what}, 3600 RPM shown {slower:,.0f} times slower. R-134a liquid at "
            f"150 °F, 55 to 150 psig.\nThe first half turn from rest: the flow is still starting up, so it isn't yet "
            f"the pump running steadily.")


def y_cut(source, name, y_in=0.0):
    s = Slice(registrationName=name, Input=source)
    s.SliceType = "Plane"
    s.SliceType.Origin = [0.0, y_in * IN, 0.0]
    s.SliceType.Normal = [0.0, 1.0, 0.0]
    return s


def rotor_face(y_in):
    """A disk the rotor's size (Ø3.100 in, centred on the shaft) across the shaft at y_in."""
    face = Transform(registrationName=f"rotor face {y_in}",
                     Input=Disk(InnerRadius=0.0, OuterRadius=1.55 * IN, CircumferentialResolution=180))
    face.Transform.Rotate = [90.0, 0.0, 0.0]
    face.Transform.Translate = [0.0, y_in * IN, 0.0]
    return face


def flat(source, view, colour, opacity=1.0):
    """A solid in one flat colour, unlit, like a section drawing's background."""
    shown = solid(source, view, colour, opacity)
    shown.Ambient, shown.Diffuse, shown.Specular = 1.0, 0.0, 0.0
    return shown


def outline(source, view, colour, width):
    """Lines, drawn thick: where a cut plane meets the walls."""
    shown = solid(source, view, colour)
    shown.RenderLinesAsTubes = 1
    shown.LineWidth = width
    return shown


def look_front():
    """The whole-pump preview: pressure on a cut through the middle of the rotor, seen from the front, drawn like a
    section: the liquid in colour, the solids behind the cut in flat grey, their edges on the cut in dark lines."""
    view = new_view()
    r = pump_case()
    times = saved_times(r)
    pressure_colours(Show(y_cut(x_window(liquid(r), "liquid, short pipes"), "mid-plane"), view), view,
                     "Upper Right Corner")
    behind = (0, -1, 0)                              # keep what lies behind the cut, seen from the front
    turning, walls = patch(r, ("rotor", "vanes"), "rotor and vanes"), x_window(patch(r, WALLS, "walls"), "walls, short")
    flat(clip(turning, behind), view, [0.55, 0.57, 0.60])
    flat(clip(walls, behind), view, [0.88, 0.89, 0.90])
    flat(rotor_face(0.01), view, [0.55, 0.57, 0.60])      # the rotor as a solid, just behind the cut
    outline(y_cut(walls, "wall edges"), view, INK2, 2.0)
    outline(y_cut(turning, "rotor and vane edges"), view, [0.15, 0.15, 0.17], 3.0)
    camera(view, (0.0, 0.0, -0.05), (-0.12, -1.0, 0.18), 13.8, angle=30)
    label_3d(view, "Inlet, 55 psig", (-4.3, 0.0, 1.05))
    label_3d(view, "Outlet, 150 psig", (2.9, 0.0, 1.05))
    hold = 2
    slower = (len(times) * hold / FPS) / times[-1]
    caption(view, pump_caption(slower, "pressure on a cut through the middle of the rotor as the vanes turn"))
    scene = GetAnimationScene()
    scene.UpdateAnimationUsingDataTimeSteps()

    def frame(i):
        scene.AnimationTime = times[i // hold]
    return view, len(times) * hold, frame


def look_glow():
    """The whole-pump preview's streamlines, lit on a dark background, the camera sweeping round."""
    view = new_view(dark=True)
    r = pump_case()
    times = saved_times(r)
    lines = PVDReader(registrationName="streamlines",
                      FileName=os.path.join(TMP, "cfd_pump", "flow", "streamlines.pvd"))
    tube = Tube(registrationName="tubes", Input=lines)
    tube.Radius = 0.012 * IN
    flow = Show(x_window(tube, "flow"), view)
    speed_colours(flow, view, dark=True)
    flow.Ambient = 0.35                             # glow a little on the dark side
    solid(patch(r, ("rotor", "vanes"), "rotor and vanes"), view, [0.55, 0.59, 0.64])
    solid(x_window(patch(r, WALLS, "walls"), "walls, short pipes"), view, [0.60, 0.75, 0.95], 0.07)
    camera(view, (0.0, 0.6, -0.4), (-0.6, -1.0, 0.65), 15.5, angle=30)
    p0 = np.array(view.CameraPosition) - np.array(view.CameraFocalPoint)
    f = list(view.CameraFocalPoint)
    hold = 2
    n_frames = len(times) * hold
    slower = (n_frames / FPS) / times[-1]
    caption(view, pump_caption(slower, "streamlines coloured by speed"), dark=True)
    scene = GetAnimationScene()
    scene.UpdateAnimationUsingDataTimeSteps()

    def frame(i):
        scene.AnimationTime = times[i // hold]
        u = ease(i / (n_frames - 1))
        a = math.radians(-35 + 105 * u)
        view.CameraFocalPoint = f
        view.CameraPosition = [b + d for b, d in zip(f, turn_z(list(p0 * (1.0 - 0.22 * u)), a))]
        view.CameraViewUp = [0, 0, 1]
    return view, n_frames, frame


def look_sweep():
    """The whole-pump preview: a cut across the shaft travelling from the front of the pump into the can and back.
    Everything in front of the cut is taken away, so the cut face shows in colour with the parts behind it."""
    view = new_view()
    r = pump_case()
    times = saved_times(r)
    behind = (0, -1, 0)
    cut = y_cut(x_window(liquid(r), "liquid, short pipes"), "cut")
    pressure_colours(Show(cut, view), view, "Upper Right Corner")
    turning, walls = patch(r, ("rotor", "vanes"), "rotor and vanes"), x_window(patch(r, WALLS, "walls"), "walls, short")
    turning_behind, walls_behind = clip(turning, behind), clip(walls, behind)
    solid(turning_behind, view, DARK_PART)
    solid(walls_behind, view, LIGHT_PART)
    edges = [y_cut(walls, "wall edges"), y_cut(turning, "rotor and vane edges")]
    outline(edges[0], view, INK2, 2.0)
    outline(edges[1], view, [0.15, 0.15, 0.17], 3.0)
    camera(view, (0.0, 1.0, -0.2), (-0.55, -1.0, 0.45), 15.5, angle=30)
    where = Text(registrationName="where")
    where.Text = ""
    w = Show(where, view)
    w.WindowLocation = "Upper Left Corner"
    w.FontSize = 26
    w.Color = INK
    hold = 2
    n_frames = len(times) * hold
    slower = (n_frames / FPS) / times[-1]
    caption(view, pump_caption(slower, "pressure on a cut across the shaft, travelling front to back and back"))
    scene = GetAnimationScene()
    scene.UpdateAnimationUsingDataTimeSteps()
    y_front, y_rear = -1.25, 1.9                    # in: just inside the front cover to the start of the can space

    def place(y):
        side = "front" if y < 0 else "rear"
        if abs(y) <= 0.29:
            return "through the rotor and its vane pockets"
        if abs(y) <= 1.04:
            return f"through the {side} end plate and its kidney ports"
        if y < 0:
            return "in front of the kidney ports"
        if y < 1.33:
            return "behind the kidney ports"
        return "the can space, round the magnet hub"

    def frame(i):
        scene.AnimationTime = times[i // hold]
        y = y_front + (y_rear - y_front) * ease(2 * i / n_frames if i < n_frames / 2 else 2 - 2 * i / n_frames)
        for s in [cut] + edges:
            s.SliceType.Origin = [0.0, y * IN, 0.0]
        for c in (turning_behind, walls_behind):
            c.ClipType.Origin = [0.0, y * IN, 0.0]
        where.Text = f"Cut at Y = {y:+.2f} in: {place(y)}"
    return view, n_frames, frame


LOOKS = {"pockets": look_pockets, "particles": look_particles, "front": look_front, "glow": look_glow,
         "sweep": look_sweep}


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in LOOKS:
        sys.exit(f"Name a look: {', '.join(LOOKS)}")
    name = sys.argv[1]
    out = os.path.join(TMP, "cfd_videos", name)
    _DisableFirstRenderCameraReset()     # else the first render moves the camera to fit everything, over ours
    view, n_frames, frame = LOOKS[name]()
    only = os.environ.get("CFD_VIDEO_FRAMES")
    frames = [int(s) for s in only.split(",")] if only else range(n_frames)
    os.makedirs(out, exist_ok=True)
    if not only:
        for old in os.listdir(out):
            if old.endswith(".png"):
                os.remove(os.path.join(out, old))
    for i in frames:
        frame(i)
        Render(view)
        SaveScreenshot(os.path.join(out, f"frame_{i:04d}.png"), view, ImageResolution=SIZE)
        if i % 25 == 0 or only:
            print(f"  {name}: frame {i + 1} of {n_frames}", flush=True)
    print(f"Wrote {len(frames)} of {n_frames} frames to {out} ({n_frames / FPS:.1f} s at {FPS} fps)")


main()
