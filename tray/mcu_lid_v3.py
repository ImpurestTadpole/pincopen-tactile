"""MCU_Lid_v3 - snap-on bottom lid for MCU_Tray_v3 (parametric, cadquery + shapely).

The lid closes the open bottom of the tray pod and protects the QT Py RP2040 and
the 5961. Its skirt slides up over the pod walls and clicks over the beads on the
tray. The skirt also fills the slots beside the board hooks, so with the lid on
the hooks cannot open and the boards are locked in.
Openings: USB-C plug (-x) and both JST plugs (+x). Holes: BOOT, RESET, LED.
The outline comes from the tray script, so re-run both after changing parameters.
"""
import cadquery as cq
import numpy as np
import shapely
from shapely.geometry import Polygon, box as sbox
import mcu_tray_v3 as T

CLR = 0.15          # skirt to wall clearance
T_SKIRT = 0.8       # skirt thickness
T_LID = 1.2         # lid plate thickness
SKIRT_TOP = -18.0   # top of skirt (gripper z)
GAP = 0.3           # lid plate below the pod wall ends (component clearance)
WIN_W, WIN_H = 4.6, 1.0   # bead windows in the skirt
BTN_D, LED_D = 2.6, 2.0   # button pin holes, LED hole

Z_TOP = T.POD_BOT - GAP          # lid plate top
Z_BOT = Z_TOP - T_LID

# pod outline from the tray parameters (rounded rectangle minus the trimmed corner)
r = 2.0
closed = sbox(T.PX0 + r, T.PY0 + r, T.PX1 - r, T.PY1 - r).buffer(r, quad_segs=16)
closed = closed.difference(sbox(T.PX0 - 5, T.PY0 - 5, T.TRIM_X - T.T_WALL, T.TRIM_Y - T.T_WALL))
outer_fill = closed.buffer(CLR + T_SKIRT, join_style=1)

# openings (gripper xy), extended outward
usb = sbox(T.PX0 - 20, T.QT_USB_Y - T.USB_W / 2, T.qp[0] + 0.6, T.QT_USB_Y + T.USB_W / 2)
jst = [sbox(T.qp[2] - 0.6, yc - T.JST_W / 2, T.PX1 + 20, yc + T.JST_W / 2) for yc in (T.QT_STEMMA_Y, T.BO_JST_Y)]
openings = shapely.union_all([usb] + jst)

ring = outer_fill.difference(closed.buffer(CLR, join_style=2))
# fillers in the outer hook slots: stop the hook tabs from opening while the lid is on
fill = []
for xc, yf, inw, outer in T.HOOKS:
    if not outer:
        continue
    x0, x1 = xc - T.HOOK_W / 2 - T.SLIT, xc + T.HOOK_W / 2 + T.SLIT
    ya, yb = yf - inw * (T.TAB_T + CLR), yf - inw * (T.T_WALL + T.SLIT + 0.2)
    fill.append(sbox(x0 + CLR, min(ya, yb), x1 - CLR, max(ya, yb)))
skirt2d = shapely.union_all([ring] + fill)
skirt2d = skirt2d.difference(openings)
plate2d = outer_fill.difference(usb)


def extrude(poly, z0, z1):
    wp = None
    geoms = [poly] if poly.geom_type == "Polygon" else list(poly.geoms)
    out = None
    for g in geoms:
        if g.area < 0.05:
            continue
        w = cq.Workplane("XY").polyline(list(g.exterior.coords)[:-1]).close().extrude(z1 - z0).translate((0, 0, z0))
        for h in g.interiors:
            w = w.cut(cq.Workplane("XY").polyline(list(h.coords)[:-1]).close().extrude(z1 - z0 + 2).translate((0, 0, z0 - 1)))
        out = w if out is None else out.union(w)
    return out


lid = extrude(plate2d, Z_BOT, Z_TOP).union(extrude(skirt2d, Z_TOP - 0.01, SKIRT_TOP))

# bead windows (bead top face at BEAD_Z; window top edge sits just above it)
for x, y, (nx, ny) in T.LID_BEADS:
    zt = T.BEAD_Z + 0.05
    if nx != 0:
        lid = lid.cut(cq.Workplane().box(4, WIN_W, WIN_H, centered=(True, True, False)).translate((x, y, zt - WIN_H)))
    else:
        lid = lid.cut(cq.Workplane().box(WIN_W, 4, WIN_H, centered=(True, True, False)).translate((x, y, zt - WIN_H)))

# BOOT / RESET pin holes and LED hole (QT Py, component side faces the lid)
for (ex, ey), d in [((5.1562, 9.398), BTN_D), ((12.5095, 2.794), BTN_D), ((13.3477, 6.4008), LED_D)]:
    x, y = T.qt(ex, ey)
    lid = lid.cut(cq.Workplane().circle(d / 2).extrude(5).translate((x, y, Z_BOT - 1)))

try:
    lid = lid.faces("<Z").edges("not %CIRCLE").chamfer(0.3)
except Exception as e:
    print("chamfer skipped", e)
result = lid

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "MCU_Lid_v3"
    cq.exporters.export(result, out + ".step")
    cq.exporters.export(result, out + ".stl", tolerance=0.02, angularTolerance=0.2)
    bb = result.val().BoundingBox()
    print("lid vol", round(result.val().Volume(), 1), "bbox", [round(v, 2) for v in (bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax)])
