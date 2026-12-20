"""MCU_Tray_v3 - PincOpen gripper electronics housing (parametric, cadquery).

Holds a QT Py RP2040 and an Adafruit 5961 STEMMA QT breakout, wired together
(5961 VIN/GND/SCL/SDA -> QT Py 3V/GND/SCL/SDA). Bolts under the stock Bottom_Plate
at the same two bottom-entry M2.5 points as MCU_Tray_v2.

Gripper frame (same as PincOpen_eFlesh_EndEffector_v5): +x toward the fingers,
+z up; plate underside z = -13.0. Boards sit component side DOWN, so the
connectors, buttons and LED face out. Boards go in from below and snap in.
Wires run in the cavity between the board backs and the roof.
All dimensions in mm. Edit the parameters below and re-run.
"""
import cadquery as cq

# ---------------- parameters ----------------
Z_PLATE = -13.0          # plate underside (tray top face)
T_ROOF = 1.2             # roof thickness
CAV = 3.0                # wire cavity between roof and board backs
T_PCB = 1.6              # PCB thickness (both boards)
POD_BOT = -22.5          # bottom of pod walls
T_WALL = 1.2             # pod wall
CLR = 0.10               # clearance around each PCB

# QT Py RP2040 (17.78 x 20.70). USB end toward -x.
QT_W, QT_L = 17.78, 20.70
POD_DX = 22.0            # shift of the whole pod toward the fingers (+x), away from the SO-101 wrist
QT_X0 = -50.2 + POD_DX   # USB edge of the PCB
QT_Y0 = -QT_W / 2        # -y edge
# 5961 breakout (17.78 x 12.70). JST edge flush with the QT Py STEMMA edge.
BO_W, BO_L = 17.78, 12.70
BO_GAP = 4.49            # gap between the boards (room for two flex tabs)

# snap hooks
HOOK = 0.30              # lip overhang under the PCB front edge
HOOK_W = 4.0             # hook tab width
TAB_T = 0.8              # flex tab thickness
SLIT = 0.5               # slit each side of an outer-wall tab

# mounting (same as v2)
SCREWS = [(-45.49, 30.0), (-0.04, -22.0)]
T_ARM = 2.5
ARM_W = 7.0
BOSS_D = 7.5
HOLE_D = 2.8             # M2.5 clearance

# connector openings
USB_W = 15.0             # USB-C plug overmould clearance (y), fits right-angle plugs
JST_W = 7.5              # JST SH plug clearance (y)

# ---------------- derived ----------------
Z_ROOF_BOT = Z_PLATE - T_ROOF
Z_BACK = Z_ROOF_BOT - CAV            # PCB back face
Z_FRONT = Z_BACK - T_PCB             # PCB front (component) face
QT_X1 = QT_X0 + QT_L                 # STEMMA edge
QT_Y1 = QT_Y0 + QT_W
BO_Y1 = QT_Y0 - BO_GAP
BO_Y0 = BO_Y1 - BO_W
BO_X1 = QT_X1
BO_X0 = BO_X1 - BO_L

# pockets (board + clearance)
qp = (QT_X0 - CLR, QT_Y0 - CLR, QT_X1 + CLR, QT_Y1 + CLR)
bp = (BO_X0 - CLR, BO_Y0 - CLR, BO_X1 + CLR, BO_Y1 + CLR)
# pod outline
PX0, PX1 = qp[0] - T_WALL - 0.3, qp[2] + T_WALL + 0.3
PY0, PY1 = bp[1] - T_WALL - SLIT, qp[3] + T_WALL + SLIT


def box(x0, y0, z0, x1, y1, z1):
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


# QT Py feature positions, Eagle (ex, ey) -> gripper (x, y), component side down
def qt(ex, ey):
    return (QT_X1 - ey, QT_Y1 - ex)


# 5961 Eagle (ex, ey) -> gripper
def bo(ex, ey):
    return (BO_X0 + ey, BO_Y0 + ex)


QT_STEMMA_Y = qt(7.0104, 2.3876)[1]
QT_USB_Y = qt(8.89, 17.92)[1]
BO_JST_Y = bo(8.89, 9.652)[1]
BO_HOLES = [bo(2.54, 10.16), bo(15.113, 10.033)]

# ---------------- body ----------------
pod = box(PX0, PY0, POD_BOT, PX1, PY1, Z_PLATE).edges("|Z").fillet(2.0)
pod = pod.edges("<Z").chamfer(0.6)
# hollow out: one open interior (boards go in from below); roof stays
pod = pod.cut(box(qp[0], bp[1], POD_BOT - 1, qp[2], qp[3], Z_ROOF_BOT))

# trim the empty corner beside the 5961 (keeps room for the 3V/GND wire loop)
TRIM_X, TRIM_Y = -45.5 + POD_DX, -15.5
pod = pod.cut(box(PX0 - 5, PY0 - 5, POD_BOT - 1, TRIM_X - T_WALL, TRIM_Y - T_WALL, Z_PLATE + 1))
pod = pod.union(box(TRIM_X - T_WALL, PY0 + 1.5, POD_BOT, TRIM_X, TRIM_Y, Z_PLATE))          # new wall along x
pod = pod.union(box(PX0 + 1.5, TRIM_Y - T_WALL, POD_BOT, TRIM_X, TRIM_Y, Z_PLATE))          # new wall along y
pod = pod.union(box(TRIM_X - T_WALL, PY0, POD_BOT, TRIM_X + 2.0, PY0 + T_WALL + SLIT, Z_PLATE))  # close corner
pod = pod.union(box(PX0, TRIM_Y - T_WALL, POD_BOT, PX0 + T_WALL + 0.3, TRIM_Y, Z_PLATE))
pod = pod.cut(box(TRIM_X, bp[1], POD_BOT - 1, qp[2], qp[1], Z_ROOF_BOT)) if False else pod

# arms + bosses
arms = cq.Workplane()
sx, sy = SCREWS[0]
# arm A runs diagonally from the pod's -x/+y corner to the screw
ax0, ay0 = PX0 + ARM_W / 2 + 1.0, PY1 - ARM_W / 2
_L = ((sx - ax0) ** 2 + (sy - ay0) ** 2) ** 0.5
import math as _m
armA = (cq.Workplane().slot2D(_L + ARM_W, ARM_W, _m.degrees(_m.atan2(sy - ay0, sx - ax0)))
        .extrude(T_ARM).translate(((sx + ax0) / 2, (sy + ay0) / 2, Z_PLATE - T_ARM)))
armA = armA.union(cq.Workplane().circle(BOSS_D / 2).extrude(T_ARM).translate((sx, sy, Z_PLATE - T_ARM)))
sx2, sy2 = SCREWS[1]
armB = box(PX1 - 2, sy2 - ARM_W / 2, Z_PLATE - T_ARM, sx2, sy2 + ARM_W / 2, Z_PLATE)
armB = armB.union(cq.Workplane().circle(BOSS_D / 2).extrude(T_ARM).translate((sx2, sy2, Z_PLATE - T_ARM)))
tray = pod.union(armA).union(armB)
for (x, y) in SCREWS:
    tray = tray.cut(cq.Workplane().circle(HOLE_D / 2).extrude(20).translate((x, y, Z_PLATE - 10)))

# board stops: QT Py corner posts (back side), 5961 shouldered locating pins
for ex, ey in [(1.0, 1.0), (16.78, 1.0), (1.0, 19.7), (16.78, 19.7)]:
    x, y = qt(ex, ey)
    tray = tray.union(cq.Workplane().circle(0.9).extrude(CAV).translate((x, y, Z_BACK)))
for x, y in BO_HOLES:
    tray = tray.union(cq.Workplane().circle(2.0).extrude(CAV).translate((x, y, Z_BACK)))
    pin = cq.Workplane().circle(1.1).extrude(T_PCB + 0.2).translate((x, y, Z_FRONT - 0.2))
    tray = tray.union(pin.faces("<Z").chamfer(0.3))

# end-wall openings
# QT Py USB-C (-x wall), open at the bottom
tray = tray.cut(box(PX0 - 1, QT_USB_Y - USB_W / 2, POD_BOT - 1, qp[0] + 0.01, QT_USB_Y + USB_W / 2, Z_BACK + 0.6))
# JST openings (+x wall): QT Py STEMMA and 5961 JST
for yc in (QT_STEMMA_Y, BO_JST_Y):
    tray = tray.cut(box(qp[2] - 0.01, yc - JST_W / 2, POD_BOT - 1, PX1 + 1, yc + JST_W / 2, Z_BACK))


# ---------------- snap hooks ----------------
HOOKS = []


def hook(xc, y_face, inward, outer):
    """Flex tab with a lip under the PCB front edge.
    y_face: pocket wall face; inward: +1 if the pocket lies at +y of the face."""
    global tray
    HOOKS.append((xc, y_face, inward, outer))
    x0, x1 = xc - HOOK_W / 2, xc + HOOK_W / 2
    if outer:  # free the tab from the wall with two slits, thin it to TAB_T
        yw0, yw1 = sorted([y_face, y_face - inward * (T_WALL + SLIT + 0.01)])
        for xs in (x0 - SLIT, x1):
            tray = tray.cut(box(xs, yw0, POD_BOT - 1, xs + SLIT, yw1, Z_BACK))
        yb0, yb1 = sorted([y_face - inward * TAB_T, y_face - inward * (T_WALL + SLIT + 0.01)])
        tray = tray.cut(box(x0, yb0, POD_BOT - 1, x1, yb1, Z_BACK))
        z_tab_top = Z_BACK
    else:      # free-hanging tab from the roof in the gap between the boards
        yb0, yb1 = sorted([y_face, y_face - inward * TAB_T])
        tray = tray.union(box(x0, yb0, Z_FRONT - 1.4, x1, yb1, Z_ROOF_BOT + 0.01))
        z_tab_top = Z_ROOF_BOT
    # tab ends just below the lip
    yb0, yb1 = sorted([y_face, y_face - inward * TAB_T])
    tray = tray.cut(box(x0 - 0.01, yb0 - 0.01, POD_BOT - 1, x1 + 0.01, yb1 + 0.01, Z_FRONT - 1.4))
    # lip: flat face at Z_FRONT - 0.05, 45 deg lead-in below
    zt = Z_FRONT - 0.05
    prof = (cq.Workplane("YZ").polyline([(y_face, zt), (y_face + inward * HOOK, zt),
                                          (y_face + inward * HOOK, zt - 0.35),
                                          (y_face, zt - 0.35 - HOOK)]).close()
            .extrude(HOOK_W).translate((x0, 0, 0)))
    tray = tray.union(prof)


# QT Py: outer (+y) wall hooks at unused A0/A1 and TX pins; inner tabs at 5V and MI/SCK
hook(-47.2 + POD_DX, qp[3], -1, True)
hook(-31.8 + POD_DX, qp[3], -1, True)
hook(-48.4 + POD_DX, qp[1], +1, False)   # inner tabs kept out of the wire crossing zone x -46..-34
hook(-31.9 + POD_DX, qp[1], +1, False)
# 5961: outer (-y) wall and inner tabs
hook(-40.0 + POD_DX, bp[1], +1, True)
hook(-33.2 + POD_DX, bp[1], +1, True)
hook(-31.9 + POD_DX, bp[3], -1, False)   # one inner tab; the two pins locate the rest

# ---------------- lid snap beads (outside of the pod walls) ----------------
BEAD_H, BEAD_P, BEAD_L, BEAD_Z = 0.8, 0.25, 4.0, -19.6   # height, protrusion, length, top-face z
LID_BEADS = [  # (x, y, outward normal) - on plain wall, clear of openings and hook slits
    (PX0, -11.5, (-1, 0)),
    (-41.8 + POD_DX, PY1, (0, 1)), (-37.2 + POD_DX, PY1, (0, 1)),
    (PX1, -14.0, (1, 0)), (PX1, -6.0, (1, 0)),
    (TRIM_X - T_WALL, -25.0, (-1, 0)),
]


def bead(x, y, n):
    nx, ny = n
    # triangle-ish ridge: flat top face (holds the lid), 45 deg lead-in below
    prof = [(0, BEAD_Z), (BEAD_P, BEAD_Z), (BEAD_P, BEAD_Z - BEAD_H + BEAD_P), (0, BEAD_Z - BEAD_H)]
    if nx != 0:
        w = cq.Workplane("XZ").polyline([(x + nx * p - nx * 0.01, z) for p, z in prof]).close().extrude(BEAD_L / 2, both=True)
        return w.translate((0, y, 0))
    w = cq.Workplane("YZ").polyline([(y + ny * p - ny * 0.01, z) for p, z in prof]).close().extrude(BEAD_L / 2, both=True)
    return w.translate((x, 0, 0))


for b in LID_BEADS:
    tray = tray.union(bead(*b))

result = tray

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "MCU_Tray_v3"
    cq.exporters.export(result, out + ".step")
    cq.exporters.export(result, out + ".stl", tolerance=0.02, angularTolerance=0.2)
    bb = result.val().BoundingBox()
    print("vol", round(result.val().Volume(), 1), "bbox", [round(v, 2) for v in (bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax)])
    print("Z_BACK", Z_BACK, "Z_FRONT", Z_FRONT, "QT", (QT_X0, QT_Y0, QT_X1, QT_Y1), "5961", (BO_X0, BO_Y0, BO_X1, BO_Y1))
    print("STEMMA y", round(QT_STEMMA_Y, 2), "USB y", round(QT_USB_Y, 2), "5961 JST y", round(BO_JST_Y, 2), "holes", BO_HOLES)
