import pcbnew

MM = pcbnew.FromMM
DIR = "/home/hatch/workspace/projects/rp2040-IO-Expander/split/zero_direct_53_v0/"
SRC = "/home/hatch/workspace/projects/rp2040-IO-Expander/split/"
OUT = DIR + "zero_direct_53.kicad_pcb"

NETS = (["GND", "VSYS", "3V3", "3V3_BAT", "3V3_USB", "VBAT", "BAT+",
         "VBAT_SENSE", "BOOST_FB", "BOOST_SW", "PR1", "CC1", "CC2",
         "USB_D+_C", "USB_D-_C", "USB_D+", "USB_D-", "SWDIO", "SWDCLK",
         "RESET", "VBUS_F", "BOOT", "STATUS_LED"]
        + ["GPIO%d" % i for i in range(16)]
        + ["GPIO%d" % i for i in range(26, 30)])

b = pcbnew.BOARD()
b.SetCopperLayerCount(4)

netmap = {}
for name in NETS:
    ni = pcbnew.NETINFO_ITEM(b, name)
    b.Add(ni)
    netmap[name] = ni

ds = b.GetDesignSettings()
nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetClearance(MM(0.15))
nc.SetTrackWidth(MM(0.20))
nc.SetViaDiameter(MM(0.45))
nc.SetViaDrill(MM(0.20))
ds.m_HoleClearance = MM(0.15)
ds.m_CopperEdgeClearance = MM(0.15)

# --- outline 18.0 x 23.5 ---
for (x1, y1, x2, y2) in [(0, 0, 18, 0), (18, 0, 18, 23.5),
                         (18, 23.5, 0, 23.5), (0, 23.5, 0, 0)]:
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pcbnew.VECTOR2I(MM(x1), MM(y1)))
    s.SetEnd(pcbnew.VECTOR2I(MM(x2), MM(y2)))
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(MM(0.05))
    b.Add(s)


def copy_fp(srcfile, ref, x, y, rot_deg, side_B, newref=None):
    sb = pcbnew.LoadBoard(srcfile)
    for fp in sb.GetFootprints():
        if fp.GetReference() == ref:
            nf = fp.Duplicate()
            b.Add(nf)
            nf.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
            nf.SetOrientation(pcbnew.EDA_ANGLE(rot_deg, pcbnew.DEGREES_T))
            if side_B and not nf.IsFlipped():
                nf.Flip(nf.GetPosition(), False)
            if not side_B and nf.IsFlipped():
                nf.Flip(nf.GetPosition(), False)
            for p in nf.Pads():
                name = p.GetNetname()
                p.SetNetCode(0)
                if name in netmap:
                    p.SetNet(netmap[name])
            if newref:
                nf.SetReference(newref)
            return nf
    raise RuntimeError("not found: %s in %s" % (ref, srcfile))


V1 = SRC + "module_board/module_board.kicad_pcb"
ZB = SRC + "zero_board/zero_board.kicad_pcb"

# --- F side ---
copy_fp(ZB, "J2", 9.00, 4.77, 0, False)                    # USB-C
copy_fp(ZB, "R1", 6.90, 3.20, 90, False)                   # CC1 5.1k
copy_fp(ZB, "R2", 11.10, 3.20, 90, False)                  # CC2 5.1k

# --- U1 MDBT53-1M: custom footprint from datasheet land pattern ---
# datasheet frame: origin at module bottom-left (top view), x east, y north.
# footprint local: lx = dx - 4.65, ly = 7.15 - dy (datasheet north = -y).
PADS53 = [
    # pin, dx, dy, net
    (1, 0.525, 10.400, "GND"), (2, 0.525, 9.425, "SWDCLK"),
    (3, 1.275, 9.050, "GPIO6"), (4, 0.525, 8.675, "SWDIO"),
    (5, 1.275, 8.300, "STATUS_LED"), (6, 0.525, 7.925, "RESET"),
    (7, 1.275, 7.550, ""), (8, 0.525, 7.175, ""),
    (9, 1.275, 6.800, ""), (10, 0.525, 6.425, ""),
    (11, 1.275, 6.050, ""), (12, 0.525, 5.675, "GPIO27"),
    (13, 1.275, 5.300, "GPIO26"), (14, 0.525, 4.925, "GPIO15"),
    (15, 1.275, 4.550, "GPIO9"), (16, 0.525, 4.175, ""),
    (17, 1.275, 3.800, "GPIO8"), (18, 0.525, 3.425, ""),
    (19, 1.275, 3.050, ""), (20, 0.525, 2.675, "GPIO4"),
    (21, 1.275, 2.300, "GPIO10"), (22, 0.525, 1.925, ""),
    (23, 1.275, 1.550, "GPIO12"), (24, 0.525, 0.600, "GND"),
    (25, 1.275, 0.600, "GPIO28"), (26, 2.025, 0.600, "GPIO14"),
    (27, 2.400, 1.550, "GPIO11"), (28, 2.775, 0.600, "GPIO13"),
    (29, 3.150, 1.550, "GPIO5"), (30, 3.525, 0.600, "GPIO0"),
    (31, 3.900, 1.550, ""), (32, 4.275, 0.600, ""),
    (33, 4.650, 1.550, ""), (34, 5.025, 0.600, ""),
    (35, 5.400, 1.550, "GPIO3"), (36, 5.775, 0.600, ""),
    (37, 6.150, 1.550, "GPIO1"), (38, 6.525, 0.600, "3V3"),
    (39, 6.900, 1.550, "GPIO2"), (40, 7.275, 0.600, ""),
    (41, 8.025, 0.600, "3V3"), (42, 8.775, 0.600, "GND"),
    (43, 7.275, 1.550, ""), (44, 8.775, 1.925, "VBUS_F"),
    (45, 7.275, 2.300, ""), (46, 8.775, 2.675, "USB_D+"),
    (47, 7.275, 3.050, ""), (48, 8.775, 3.425, "USB_D-"),
    (49, 7.275, 3.800, ""), (50, 8.775, 4.175, ""),
    (51, 7.275, 4.550, ""), (52, 8.775, 4.925, ""),
    (53, 7.275, 5.300, ""), (54, 8.775, 5.675, ""),
    (55, 7.275, 6.050, ""), (56, 8.775, 6.425, ""),
    (57, 7.275, 6.800, "BOOT"), (58, 8.775, 7.175, ""),
    (59, 7.275, 7.550, ""), (60, 8.775, 7.925, "VBAT_SENSE"),
    (61, 8.700, 10.400, "GND"), (62, 2.275, 8.450, "GPIO29"),
    (63, 2.925, 8.450, ""), (64, 3.675, 8.450, "GPIO7"),
    (65, 4.425, 8.450, ""),
]
u1 = pcbnew.FOOTPRINT(b)
u1.SetReference("U1")
u1.SetValue("MDBT53-1M")
for (num, dx, dy, net) in PADS53:
    p = pcbnew.PAD(u1)
    p.SetNumber(str(num))
    p.SetShape(pcbnew.PAD_SHAPE_RECT)
    p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
    # pads in bottom/top rows: long axis vertical (0.40 x 0.55);
    # column pads: 0.55 x 0.40. Pins 23/43 are column bottoms.
    if dy in (0.600, 8.450) or (dy == 1.550 and num not in (23, 43)):
        p.SetSize(pcbnew.VECTOR2I(MM(0.40), MM(0.55)))
    else:
        p.SetSize(pcbnew.VECTOR2I(MM(0.55), MM(0.40)))
    p.SetPosition(pcbnew.VECTOR2I(MM(dx - 4.65), MM(7.15 - dy)))
    ls = pcbnew.LSET()
    ls.AddLayer(pcbnew.F_Cu)
    ls.AddLayer(pcbnew.F_Paste)
    ls.AddLayer(pcbnew.F_Mask)
    p.SetLayerSet(ls)
    if net:
        p.SetNet(netmap[net])
    u1.Add(p)
# body outline on F.Fab: 9.3 x 14.3 around origin
body = pcbnew.PCB_SHAPE(u1)
body.SetShape(pcbnew.SHAPE_T_RECT)
body.SetStart(pcbnew.VECTOR2I(MM(-4.65), MM(-7.15)))
body.SetEnd(pcbnew.VECTOR2I(MM(4.65), MM(7.15)))
body.SetLayer(pcbnew.F_Fab)
body.SetWidth(MM(0.05))
u1.Add(body)
b.Add(u1)
u1.SetPosition(pcbnew.VECTOR2I(MM(9.00), MM(14.45)))
u1.SetOrientation(pcbnew.EDA_ANGLE(180, pcbnew.DEGREES_T))

# --- B side ---
copy_fp(ZB, "U1", 8.30, 3.50, 0, True, newref="U5")        # USBLC6 ESD
copy_fp(ZB, "SW2", 14.70, 3.70, 0, True, newref="RST")     # reset tact TS-1088
copy_fp(V1, "U2", 11.30, 4.90, 90, True)                   # TPS7A2033 LDO
copy_fp(V1, "C1", 6.60, 6.30, 0, True)                     # LDO in 10u (VSYS)
r22 = copy_fp(V1, "R13", 9.90, 7.30, 0, True, newref="R22")  # VBUS series 2.2
for p in r22.Pads():
    p.SetNet(netmap["VSYS"] if p.GetNumber() == "1" else netmap["VBUS_F"])
c24 = copy_fp(V1, "C5", 7.60, 8.60, 0, True, newref="C24")   # VBUS cap 4.7u
for p in c24.Pads():
    p.SetNet(netmap["VBUS_F"] if p.GetNumber() == "1" else netmap["GND"])
copy_fp(V1, "C10", 4.80, 8.10, 0, True)                    # 3V3 decoupling 10u
copy_fp(V1, "C2", 10.90, 9.05, 0, True)                    # LDO out 10u (3V3_USB)
copy_fp(V1, "C11", 5.00, 10.30, 0, True)                   # 3V3 decoupling 100n
copy_fp(V1, "R11", 14.00, 11.90, 0, True)                  # sense 1M
copy_fp(V1, "C5", 7.50, 12.20, 0, True)                    # boost out 22u
copy_fp(V1, "U3", 10.70, 12.30, 0, True)                   # TPS61099 boost
copy_fp(V1, "R12", 14.55, 13.80, 90, True)                 # sense 1M
copy_fp(V1, "L1", 10.30, 14.40, 0, True)                   # 2.2uH
copy_fp(V1, "C4", 8.90, 16.40, 0, True)                    # VBAT in 10u
copy_fp(V1, "U4", 11.90, 17.30, 0, True)                   # TPS2116 mux
copy_fp(V1, "SW3", 6.30, 17.25, 270, True)                 # battery switch PCM12
copy_fp(V1, "R4", 10.90, 19.90, 0, True)                  # PR1 180k
copy_fp(V1, "R5", 12.70, 19.60, 0, True)                   # PR1 100k
copy_fp(V1, "C6", 14.00, 7.30, 0, True)                    # mux decap 100n
copy_fp(V1, "R13", 8.30, 19.30, 0, True)                   # FB 576k
copy_fp(V1, "R14", 8.30, 20.10, 0, True)                   # FB 249k

# --- J1 castellation: 23 PTH, same geometry as zero_direct_v0 ---
cast = pcbnew.FOOTPRINT(b)
cast.SetReference("J1")
cast.SetValue("ZERO-EDGE-23")
left = [(1.59, "VSYS"), (4.13, "GND"), (6.67, "3V3"), (9.21, "GPIO29"),
        (11.75, "GPIO28"), (14.29, "GPIO27"), (16.83, "GPIO26"),
        (19.37, "GPIO15"), (21.92, "GPIO14")]
right = [(1.59, "GPIO0"), (4.13, "GPIO1"), (6.67, "GPIO2"), (9.21, "GPIO3"),
         (11.75, "GPIO4"), (14.29, "GPIO5"), (16.83, "GPIO6"),
         (19.37, "GPIO7"), (21.92, "GPIO8")]
bottom = [(3.93, "GPIO13"), (6.47, "GPIO12"), (9.01, "GPIO11"),
          (11.55, "GPIO10"), (14.09, "GPIO9")]
pads_spec = []
for (y, n) in left:
    pads_spec.append((1.38, y, 2.40, 1.70, n))
for (y, n) in right:
    pads_spec.append((16.62, y, 2.40, 1.70, n))
for (x, n) in bottom:
    pads_spec.append((x, 21.92, 1.70, 2.40, n))
for i, (x, y, sx, sy, n) in enumerate(pads_spec):
    p = pcbnew.PAD(cast)
    p.SetNumber(str(i + 1))
    p.SetShape(pcbnew.PAD_SHAPE_OVAL)
    p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    p.SetSize(pcbnew.VECTOR2I(MM(sx), MM(sy)))
    p.SetDrillSize(pcbnew.VECTOR2I(MM(0.90), MM(0.90)))
    p.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
    p.SetLayerSet(pcbnew.LSET.AllCuMask())
    p.SetNet(netmap[n])
    cast.Add(p)
b.Add(cast)

# --- J5 SWD: 4 PTH vertical column on the east strip, 1.27 pitch ---
swd = pcbnew.FOOTPRINT(b)
swd.SetReference("J5")
swd.SetValue("SWD")
for i, (dy, n) in enumerate([(0.0, "3V3"), (1.27, "SWDIO"),
                             (2.54, "SWDCLK"), (3.81, "GND")]):
    p = pcbnew.PAD(swd)
    p.SetNumber(str(i + 1))
    p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    p.SetSize(pcbnew.VECTOR2I(MM(1.0), MM(1.0)))
    p.SetDrillSize(pcbnew.VECTOR2I(MM(0.65), MM(0.65)))
    p.SetPosition(pcbnew.VECTOR2I(MM(0), MM(dy)))
    p.SetLayerSet(pcbnew.LSET.AllCuMask())
    p.SetNet(netmap[n])
    swd.Add(p)
b.Add(swd)
swd.SetPosition(pcbnew.VECTOR2I(MM(14.40), MM(15.90)))

# --- BAT1: 2 SMD pads on B ---
bat = pcbnew.FOOTPRINT(b)
bat.SetReference("BAT1")
for i, (x, y, n) in enumerate([(4.30, 11.95, "BAT+"), (12.90, 10.20, "GND")]):
    p = pcbnew.PAD(bat)
    p.SetNumber(str(i + 1))
    p.SetShape(pcbnew.PAD_SHAPE_RECT)
    p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
    p.SetSize(pcbnew.VECTOR2I(MM(1.7), MM(1.7)))
    p.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
    ls = pcbnew.LSET()
    ls.AddLayer(pcbnew.B_Cu)
    ls.AddLayer(pcbnew.B_Paste)
    ls.AddLayer(pcbnew.B_Mask)
    p.SetLayerSet(ls)
    p.SetNet(netmap[n])
    bat.Add(p)
b.Add(bat)

# --- GND zones on all 4 copper layers ---
for layer in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer)
    z.SetNet(netmap["GND"])
    z.SetLocalClearance(MM(0.20))
    z.SetMinThickness(MM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    ch = pcbnew.SHAPE_LINE_CHAIN()
    for (x, y) in [(0.3, 0.3), (17.7, 0.3), (17.7, 23.2), (0.3, 23.2)]:
        ch.Append(pcbnew.VECTOR2I(MM(x), MM(y)))
    ch.SetClosed(True)
    z.Outline().AddOutline(ch)
    b.Add(z)

# --- antenna keepout rule area (no copper pour, all layers) ---
zone = pcbnew.ZONE(b)
zone.SetIsRuleArea(True)
zone.SetDoNotAllowTracks(False)
zone.SetDoNotAllowVias(False)
zone.SetDoNotAllowCopperPour(True)
zone.SetDoNotAllowPads(False)
zone.SetLayerSet(pcbnew.LSET.AllCuMask())
ch = pcbnew.SHAPE_LINE_CHAIN()
for (x, y) in [(2.58, 17.90), (15.42, 17.90), (15.42, 23.5), (2.58, 23.5)]:
    ch.Append(pcbnew.VECTOR2I(MM(x), MM(y)))
ch.SetClosed(True)
zone.Outline().AddOutline(ch)
b.Add(zone)

# --- antenna feed small keepout (top layer only, approx from datasheet) ---
zone2 = pcbnew.ZONE(b)
zone2.SetIsRuleArea(True)
zone2.SetDoNotAllowTracks(False)
zone2.SetDoNotAllowVias(False)
zone2.SetDoNotAllowCopperPour(True)
zone2.SetDoNotAllowPads(False)
ls = pcbnew.LSET()
ls.AddLayer(pcbnew.F_Cu)
zone2.SetLayerSet(ls)
ch = pcbnew.SHAPE_LINE_CHAIN()
for (x, y) in [(9.70, 17.00), (11.10, 17.00), (11.10, 17.90), (9.70, 17.90)]:
    ch.Append(pcbnew.VECTOR2I(MM(x), MM(y)))
ch.SetClosed(True)
zone2.Outline().AddOutline(ch)
b.Add(zone2)

pcbnew.SaveBoard(OUT, b)
print("saved", OUT)
print("footprints:", len(list(b.GetFootprints())))
