"""ParaView view of the whole-pump CFD (calcs/cfd_pump.py): the liquid as a 3D shape, cut open along the port axes and
coloured by pressure, the rotor and vane faces turning, and the pump's other walls as a faint shell. Pan, zoom and
play it in ParaView.

Run it in ParaView, not with uv:
    /Applications/ParaView-6.2.1.app/Contents/MacOS/paraview --script=calcs/cfd_pump_view.py

It opens tmp/cfd_pump/case.foam (run calcs/cfd_pump.py first; it merges the saved time steps). In ParaView: drag to
turn the view, scroll to zoom, shift-drag to pan, and press play in the toolbar. To colour by speed, pick
"speed_ft_s" in the colouring box above the view. The eye icons in the Pipeline Browser show and hide each part.
"""

import os

from paraview.simple import (Calculator, Clip, ColorBy, ExtractBlock, GetActiveViewOrCreate, GetAnimationScene,
                             GetColorTransferFunction, GetScalarBar, OpenFOAMReader, PVDReader, Render, Show, Tube)

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
CASE = os.environ.get("PUMP_CASE") or os.path.abspath(os.path.join(HERE, "..", "tmp", "cfd_pump", "case.foam"))
PSI = 6894.757
ATM = 14.696
FT = 0.3048
IN = 0.0254
MOVING = ("rotor", "vanes")
SHELL = ("housing", "frontCover", "endPlates", "camRing", "can", "rotating", "slotWalls", "ring")
STUB_IN = 4.45               # how far along X to show, either side: the port faces plus 0.9 in of pipe
BLUES = [(0.0, (0.80, 0.89, 0.99)), (0.5, (0.14, 0.49, 0.88)), (1.0, (0.05, 0.24, 0.49))]   # light low, dark high


def clip(source, name, normal, origin=(0.0, 0.0, 0.0), invert=1):
    c = Clip(registrationName=name, Input=source)
    c.ClipType = "Plane"
    c.ClipType.Origin = list(origin)
    c.ClipType.Normal = list(normal)
    c.Invert = invert
    return c


def cut_open(source, name):
    """The lower half (below the port axes), and no more pipe than STUB_IN either side."""
    s = clip(source, f"{name}, lower half", (0, 0, 1))
    s = clip(s, f"{name}, -X end", (-1, 0, 0), (-STUB_IN * IN, 0, 0))
    return clip(s, name, (1, 0, 0), (STUB_IN * IN, 0, 0))


foam = OpenFOAMReader(registrationName="pump", FileName=CASE)
foam.MeshRegions = ["internalMesh"] + [f"patch/{p}" for p in MOVING + SHELL]
foam.CellArrays = ["p", "U"]
foam.UpdatePipelineInformation()

# the liquid, in US units
liquid = ExtractBlock(registrationName="liquid", Input=foam, Selectors=["/Root/internalMesh"])
psig = Calculator(registrationName="pressure", Input=liquid, AttributeType="Cell Data",
                  ResultArrayName="pressure_psig", Function=f"p/{PSI}-{ATM}")
speed = Calculator(registrationName="speed", Input=psig, AttributeType="Cell Data",
                   ResultArrayName="speed_ft_s", Function=f"mag(U)/{FT}")
liquid_cut = cut_open(speed, "liquid, cut open")
moving = ExtractBlock(registrationName="rotor and vanes", Input=foam,
                      Selectors=[f"/Root/boundary/{p}" for p in MOVING])
shell = cut_open(ExtractBlock(registrationName="walls", Input=foam,
                              Selectors=[f"/Root/boundary/{p}" for p in SHELL]), "walls, cut open")

view = GetActiveViewOrCreate("RenderView")
view.UseColorPaletteForBackground = 0
view.Background = [1.0, 1.0, 1.0]
view.OrientationAxesVisibility = 0

shown = Show(liquid_cut, view)
ColorBy(shown, ("CELLS", "pressure_psig"))
lut = GetColorTransferFunction("pressure_psig")
lut.RGBPoints = [v for x, rgb in BLUES for v in (40.0 + x * 130.0, *rgb)]
lut.AutomaticRescaleRangeMode = "Never"
bar = GetScalarBar(lut, view)
bar.Title = "Pressure, psig"
bar.ComponentTitle = ""
bar.TitleColor = bar.LabelColor = [0.1, 0.1, 0.1]
bar.RangeLabelFormat = "%.0f"
bar.LabelFormat = "%.0f"
bar.UseCustomLabels = 1
bar.CustomLabels = [55.0, 100.0, 150.0]
bar.AddRangeLabels = 0
shown.SetScalarBarVisibility(view, True)
shown.Opacity = 0.3                  # a see-through hull, so the streamlines inside show
speed_lut = GetColorTransferFunction("speed_ft_s")
speed_lut.UseLogScale = 1
speed_lut.AutomaticRescaleRangeMode = "Never"
speed_lut.RGBPoints = [0.5, 0.97, 0.66, 0.47, 5.0, 0.96, 0.45, 0.19, 100.0, 0.56, 0.22, 0.05]   # mid to dark orange

# the flow: streamlines at each saved moment, traced by calcs/cfd_pump_flow.py (ParaView's own tracer can't cross
# the sliding interfaces), as tubes coloured by speed
lines = PVDReader(registrationName="streamlines", FileName=os.path.join(os.path.dirname(CASE), "flow",
                                                                         "streamlines.pvd"))
tube = Tube(registrationName="tubes", Input=lines)       # tubes first: Tube takes only lines, not clipped grids
tube.Radius = 0.01 * IN
flow = clip(clip(tube, "flow, -X end", (-1, 0, 0), (-STUB_IN * IN, 0, 0)), "flow", (1, 0, 0), (STUB_IN * IN, 0, 0))
t = Show(flow, view)
ColorBy(t, ("POINTS", "speed_ft_s"))
t.SetScalarBarVisibility(view, True)
speed_lut.AutomaticRescaleRangeMode = "Never"   # again, once coloured: colouring rescales it to the data
speed_lut.UseLogScale = 1
speed_lut.RGBPoints = [0.5, 0.97, 0.66, 0.47, 5.0, 0.96, 0.45, 0.19, 100.0, 0.56, 0.22, 0.05]
speed_bar = GetScalarBar(speed_lut, view)
speed_bar.UseCustomLabels = 1
speed_bar.CustomLabels = [1.0, 3.0, 10.0, 30.0, 100.0]
speed_bar.AddRangeLabels = 0
speed_bar.LabelFormat = "%.0f"
speed_bar.Title = "Speed, ft/s"
speed_bar.ComponentTitle = ""
speed_bar.TitleColor = speed_bar.LabelColor = [0.1, 0.1, 0.1]
speed_bar.WindowLocation = "Upper Right Corner"

parts = Show(moving, view)
ColorBy(parts, None)
parts.DiffuseColor = parts.AmbientColor = [0.29, 0.31, 0.33]

walls = Show(shell, view)
ColorBy(walls, None)
walls.DiffuseColor = walls.AmbientColor = [0.70, 0.72, 0.75]
walls.Opacity = 0.18

# from above and in front, the motor end away from the viewer
view.CameraPosition = [-0.045, -0.15, 0.17]
view.CameraFocalPoint = [0.0, 0.012, -0.012]
view.CameraViewUp = [0.0, 0.7, 0.7]
view.CameraViewAngle = 30
scene = GetAnimationScene()
scene.UpdateAnimationUsingDataTimeSteps()
Render(view)
