import pcbnew
from pcbnew import ToMM

PATH = "/home/hatch/workspace/projects/rp2040-IO-Expander/split/zero_direct_53_v0/zero_direct_53.kicad_pcb"
b = pcbnew.LoadBoard(PATH)

LAYERS = [(pcbnew.F_Cu, "F"), (pcbnew.In1_Cu, "In1"),
          (pcbnew.In2_Cu, "In2"), (pcbnew.B_Cu, "B")]

# collect pads: (ref, num, netcode, netname, bbox per layer set, drill r, center)
pads = []
fps = {}
for fp in b.GetFootprints():
    ref = fp.GetReference()
    fps[ref] = fp
    n = len(fp.Pads())
    for i in range(n):
        p = fp.Pads()[i]
        bb = p.GetBoundingBox()
        pads.append({
            "ref": ref, "num": p.GetNumber(),
            "netcode": p.GetNetCode(), "net": p.GetNetname(),
            "xmin": ToMM(bb.GetLeft()), "xmax": ToMM(bb.GetRight()),
            "ymin": ToMM(bb.GetTop()), "ymax": ToMM(bb.GetBottom()),
            "layers": set(p.GetLayerSet().Seq()),
            "drill": ToMM(p.GetDrillSize().x) / 2.0,
            "cx": ToMM(p.GetPosition().x), "cy": ToMM(p.GetPosition().y),
            "pth": p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH,
        })

uid = 0
for pd in pads:
    if pd["netcode"] == 0:
        uid += 1
        pd["netkey"] = ("NC", uid)
    else:
        pd["netkey"] = ("NET", pd["netcode"])


def gap(a, c):
    gx = max(a["xmin"] - c["xmax"], c["xmin"] - a["xmax"])
    gy = max(a["ymin"] - c["ymax"], c["ymin"] - a["ymax"])
    if gx < 0 and gy < 0:
        return -min(-gx, -gy)  # overlap depth (negative)
    return max(gx, gy)


print("=== per-layer different-net pad bbox clearance ===")
for lid, lname in LAYERS:
    lp = [p for p in pads if lid in p["layers"]]
    worst = []
    minv = 99.0
    for i in range(len(lp)):
        for j in range(i + 1, len(lp)):
            a, c = lp[i], lp[j]
            if a["ref"] == c["ref"] or a["netkey"] == c["netkey"]:
                continue
            g = gap(a, c)
            if g < minv:
                minv = g
            if g < 0.15:
                worst.append((round(g, 3), a["ref"] + "." + a["num"] + "(" + a["net"] + ")",
                              c["ref"] + "." + c["num"] + "(" + c["net"] + ")"))
    worst.sort()
    print("%s: pads=%d min=%.3f  pairs<0.15: %d" % (lname, len(lp), minv, len(worst)))
    for w in worst[:12]:
        print("   ", w)

print("=== drill-to-drill (PTH, edge distance) ===")
pth = [p for p in pads if p["pth"]]
minv = 99.0
bad = []
for i in range(len(pth)):
    for j in range(i + 1, len(pth)):
        a, c = pth[i], pth[j]
        d = ((a["cx"] - c["cx"]) ** 2 + (a["cy"] - c["cy"]) ** 2) ** 0.5 - a["drill"] - c["drill"]
        if d < minv:
            minv = d
        if d < 0.25:
            bad.append((round(d, 3), a["ref"] + "." + a["num"], c["ref"] + "." + c["num"]))
bad.sort()
print("PTH pads=%d min drill edge=%.3f  pairs<0.25: %d" % (len(pth), minv, len(bad)))
for w in bad[:12]:
    print("   ", w)

print("=== module geometry ===")
MOD = (4.35, 7.30, 13.65, 21.60)  # x0,y0,x1,y1 body rect
print("U1 body rect: x %.2f..%.2f  y %.2f..%.2f" % (MOD[0], MOD[2], MOD[1], MOD[3]))
print("margins: W %.2f  E %.2f  N %.2f  S %.2f" %
      (MOD[0] - 0.0, 18.0 - MOD[2], MOD[1] - 0.0, 23.5 - MOD[3]))
ANT = (4.35, 17.90, 13.65, 21.60)
KO = (2.58, 17.90, 15.42, 23.50)
inside = ANT[0] >= KO[0] and ANT[1] >= KO[1] and ANT[2] <= KO[2] and ANT[3] <= KO[3]
print("antenna zone %s inside keepout %s: %s" % (ANT, KO, inside))
print("antenna zone size: %.2f x %.2f (datasheet: 9.3 x 3.7)" %
      (ANT[2] - ANT[0], ANT[3] - ANT[1]))

print("=== castellation (J1) pad intrusion into keepout ===")
tot = 0.0
for pd in pads:
    if pd["ref"] != "J1":
        continue
    ox = max(0.0, min(pd["xmax"], KO[2]) - max(pd["xmin"], KO[0]))
    oy = max(0.0, min(pd["ymax"], KO[3]) - max(pd["ymin"], KO[1]))
    if ox > 0 and oy > 0:
        tot += ox * oy
        print("   J1.%s (%s) overlap %.2f mm2" % (pd["num"], pd["net"], ox * oy))
print("total J1 copper inside keepout: %.2f mm2" % tot)

print("=== B-side footprints intersecting U1 body rect ===")
for fp in b.GetFootprints():
    if not fp.IsFlipped():
        continue
    bb = fp.GetBoundingBox()
    x0, x1 = ToMM(bb.GetLeft()), ToMM(bb.GetRight())
    y0, y1 = ToMM(bb.GetTop()), ToMM(bb.GetBottom())
    ox = max(0.0, min(x1, MOD[2]) - max(x0, MOD[0]))
    oy = max(0.0, min(y1, MOD[3]) - max(y0, MOD[1]))
    if ox > 0 and oy > 0:
        print("   %s bbox x %.2f..%.2f y %.2f..%.2f (overlap %.1f mm2)" %
              (fp.GetReference(), x0, x1, y0, y1, ox * oy))

print("=== SWD (J5) checks ===")
for pd in pads:
    if pd["ref"] == "J5":
        print("   J5.%s (%s) center (%.2f, %.2f) pad x %.2f..%.2f" %
              (pd["num"], pd["net"], pd["cx"], pd["cy"], pd["xmin"], pd["xmax"]))
print("J5 pad west edge to U1 pad east edge (13.40): %.2f" % (13.90 - 13.40))
print("J5 pad west edge to U1 body east edge (13.65): %.2f" % (13.90 - 13.65))
print("J5 pad east edge to J1 right-column pad west edge (15.42): %.2f" % (15.42 - 14.90))
