"""Draw the version 1.2 figures offline using only the published tables."""
from pathlib import Path
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
INK, SOFT, GRID = "#f4f8fb", "#bfd1db", "#2c4659"
BG, GOLD, TEAL = "#0b1d2c", "#ffb465", "#58e1ce"
PANEL, BAND, BLUE = "#112c40", "#155657", "#92c2ff"
PATHS = ["PRI3", "adjusted", "jet24.7", "level8", "level24.7"]
LABELS = ["8 NM reversal", "7.5 NM reversal", "24.7 NM cloud fit",
          "8 NM early fit", "24.7 NM early fit"]
mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13,
                     "text.color": INK, "axes.facecolor": BG,
                     "xtick.color": SOFT, "ytick.color": SOFT,
                     "lines.solid_capstyle": "round", "axes.edgecolor": BG})


def read(name):
    return pd.read_csv(ROOT / (name + ".csv"))


class Plate:
    """Layout coordinates in 1/100 inch, measured from top left."""
    def __init__(self, height, topic, title, caption):
        self.h = height
        self.f = plt.figure(figsize=(11, height/100), dpi=180, facecolor=BG)
        self.txt(46, 38, "GIMBAL   /   1.2     +     " + topic, 13, TEAL, True)
        self.txt(1054, 38, "Alex Boge    @alexboge", 13, SOFT, True, "right")
        self.txt(44, 98, title, 28, INK, True)
        self.txt(46, 142, caption, 15, SOFT)
        self.rule(46, 174, 1054)

    def txt(self, x, y, msg, size=14, color=INK, bold=False, align="left"):
        return self.f.text(x/1100, 1-y/self.h, msg, va="center", ha=align,
                           fontsize=size, color=color, weight="bold" if bold else "normal")

    def rule(self, left, y, right, color=GRID, width=1, style="-"):
        self.f.add_artist(Line2D([left/1100, right/1100], [1-y/self.h]*2,
                                 color=color, linewidth=width, linestyle=style))

    def ax(self, x, y, w, h):
        a = self.f.add_axes((x/1100, 1-(y+h)/self.h, w/1100, h/self.h))
        a.spines[:].set_visible(False)
        a.tick_params(length=0, pad=9, labelsize=12)
        a.set_axisbelow(True)
        return a

    def save(self, filename):
        self.f.canvas.draw()
        for t in self.f.texts:
            b = t.get_window_extent()
            if b.x0 < 0 or b.x1 > self.f.bbox.width:
                raise ValueError(t.get_text())
        self.f.savefig(ROOT / "figures" / (filename+".png"), metadata={"Software":"Matplotlib"})
        plt.close(self.f)


def turn():
    page = Plate(819, "CAMERA GEOMETRY", "How much of the turn can we predict?",
                 "Five outlines from the Navy video, measured at the same scale and contrast threshold.")
    m = read("out/measurements").query("method == '60'").set_index("index0")
    for x, (frame, group) in zip(np.linspace(144, 956, 5), read("figures/pixels").groupby("frame")):
        pts = group[["x", "y"]].to_numpy()
        assert len(pts) == m.loc[frame, "area"]
        pts = pts - pts.mean(axis=0)
        a = page.ax(x-74, 181, 148, 148)
        a.set_xlim(-18,18)
        a.set_ylim(18,-18)
        a.axis("off")
        a.add_patch(plt.Circle((0,0), 17, facecolor=PANEL, edgecolor=GRID, lw=1))
        corners = np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*.5
        a.add_collection(PolyCollection(pts[:,None,:]+corners, facecolors=TEAL,
                                        edgecolors="none", antialiased=False))
        theta = np.deg2rad(m.loc[frame,"angle"])
        a.plot(*np.outer([np.cos(theta),np.sin(theta)],[-16,16]), color=INK, lw=3)
        a.plot(*np.outer([np.cos(theta),np.sin(theta)],[-16,16]), color=BG, lw=1.2)
        page.txt(x, 349, f"Frame {frame}", 12.5, SOFT, True, "center")

    p = read("t11/prediction").pred_change.to_numpy()
    q = np.unwrap(m.angle.values, period=180)
    measured = np.median(q[:30]) - q
    ideal = np.median(p[:30]) - p
    page.txt(46, 405, "Counterclockwise change", 15, INK, True)
    page.rule(488,405,532,TEAL,3)
    page.txt(545,405,"Measured  111.88°",13.5,TEAL,True)
    page.rule(784,405,828,GOLD,3,"--")
    page.txt(841,405,"Model  112.31°",13.5,GOLD,True)
    a = page.ax(112, 440, 910, 215)
    a.set(xlim=(600,1030),ylim=(-12,131))
    a.set_yticks(np.arange(0,121,30),[f"{v}°" for v in range(0,121,30)])
    a.set_xticks(np.arange(600,1001,100))
    a.grid(axis="y", color=GRID)
    a.plot(m.index, measured, color=TEAL, lw=2.5)
    a.plot(np.arange(len(p)), ideal, color=GOLD, lw=2.8, dashes=(5,3))
    page.txt(565, 713, "Video frame  /  counted from zero",12,SOFT,False,"center")
    page.rule(46, 740, 1054)
    page.txt(46, 767, "The net turns agree within 0.43°. The strongest 15-frame swing differs.",15,INK,True)
    page.txt(46, 797, "First vs. last 30-frame medians. The model’s peak came 1.8 s early and was half as large.",14,SOFT)
    page.save("turn")


def shape():
    d = read("t15/settings")
    m = read("t15/measured")
    page = Plate(782, "IMAGE SHAPE", "The patch grew rounder as it turned",
                 "Each dot is one optical setting. Shading spans nine ways of outlining the recorded image.")
    page.txt(46,224,"Flight model",15,INK,True)
    for key, left, title, lim, ticks in [
        ("area",300,"Area change",(-2,10),[-2,0,3,6,9]),
        ("aspect",709,"Long / short axis ratio",(-12,4),[-12,-8,-4,0,4])]:
        center = left+166
        page.txt(center,212,title,15,INK,True,"center")
        lo, hi = m[key].min(), m[key].max()
        page.txt(center,245,f"{lo:+.2f}% to {hi:+.2f}% measured",12.5,TEAL,True,"center")
        a = page.ax(left,268,332,291)
        a.set_xlim(*lim)
        a.set_ylim(4.5,-.5)
        a.set_xticks(ticks, [f"{k}%" for k in ticks])
        a.set_yticks([])
        a.axvspan(lo,hi,color=BAND,linewidth=0)
        a.axvline(0,color=SOFT,lw=1,alpha=.6)
        for i, model in enumerate(PATHS):
            rows = d[d.path==model].sort_values("optical_setting")
            assert len(rows)==8
            if key=="area":
                page.txt(46, 268+(i+.5)*291/5, LABELS[i], 14, INK, True)
            a.axhline(i+.5, color=GRID,lw=1)
            a.scatter(rows[key], i+np.linspace(-.32,.32,8), s=45, c=GOLD,
                      edgecolors=BG, linewidths=.65, zorder=4)
        count = int(d[key].between(lo,hi).sum())
        page.txt(center,626,f"{count} of 40 in range",17,TEAL if count else GOLD,True,"center")
    page.rule(46,662,1054)
    page.txt(46,695,"The largest modeled drop in axis ratio was 4.11%. The smallest measured drop was 8.35%.",14,INK,True)
    page.txt(46,730,"The shaded spans show measurement sensitivity. The 40 comparisons share one video.",13.5,SOFT)
    page.txt(46,758,"Medians of frames 700–759 and 971–1030. NM denotes the starting distance in nautical miles.",13.5,SOFT)
    page.save("shape")


def times():
    m = read("t14/events").query("method == '60'").sort_values("event")
    b = read("t14/anchors").set_index("path").loc["PRI3 grid"]
    grid = read("t14/coverage")
    g = grid[(grid.group=="6-8 NM, 10-20% closure") & (grid.endpoint=="p10")].iloc[0]
    page = Plate(762, "EVENT TIMING", "Which turn follows the reversal?",
                 "The published 8 NM path reverses after the first image turn and before the sustained turn.")
    a = page.ax(66,188,968,225)
    a.set(xlim=(684,1016), ylim=(0,1))
    a.set_xticks(np.arange(700,1001,50))
    a.set_yticks([])
    a.grid(color=GRID,axis="x")
    for (_,row), name in zip(m.iterrows(),["First","Second","Sustained","Last"]):
        a.add_patch(Rectangle((row.p10,.6),row.p90-row.p10,.095,color=TEAL))
        a.text((row.p10+row.p90)/2,.75,name,ha="center",weight="bold",fontsize=13)
    a.vlines(b.turn,.14,.87,color=GOLD,lw=2)
    a.text(b.turn,.9,"Modeled reversal",color=GOLD,ha="center",weight="bold",fontsize=13)
    end = m.p10.iloc[2]
    a.annotate("",(b.turn,.30),(end,.30),arrowprops={"arrowstyle":"<->","color":GOLD,"lw":1.9})
    a.vlines(end,.27,.57,color=TEAL,lw=1,ls="--")
    a.text((b.turn+end)/2,.38,f"{b.lead_to_step3_s:.2f} s",color=GOLD,ha="center",weight="bold")
    a.text(1015,.065,"Frame",ha="right",color=SOFT,fontsize=11,backgroundcolor=BG)
    page.txt(46,475,"Teal bars span 10% to 90% of each measured turn. Frame numbers start at zero.",13.5,SOFT)
    page.rule(46,505,1054)
    page.txt(46,541,"How often is a reversal within two seconds before an image turn?",16,INK,True)
    for i,(label,key) in enumerate([("Sustained turn only","main_0to2s"),("Any of the four turns","any_0to2s")]):
        y=589+i*52
        page.txt(46,y,label,14,INK,True)
        frac=g[key]/g.n
        page.rule(388,y,854,GRID,12)
        page.rule(388,y,388+466*frac,TEAL,12)
        page.txt(1048,y,f"{frac:.1%}",18,TEAL,True,"right")
    page.txt(46,699,"10,472 related scenarios starting at 6–8 NM with 10–20% closure. These shares describe",13.5,SOFT)
    page.txt(46,725,"the selected models. The video supplies no synchronized radar time for a reversal.",13.5,SOFT)
    page.save("timing")


def flights():
    data = read("t15/comparison").set_index("path").loc[PATHS]
    page = Plate(700, "FIVE FLIGHT PATHS", "Two flights can start at the same range",
                 "The two 24.7 NM examples give different answers. Each row keeps one flight throughout.")
    titles = [("Minimum airspeed", "knots", "min_air_kt", 380, 1),
              ("Bearing error", "degrees RMS", "az_rms", 1.9, 3),
              ("Cloud error", "pixels RMS", "cloud_rms", 107, 2)]
    for j, (title, units, column, limit, decimals) in enumerate(titles):
        x = 300 + j*264
        page.txt(x,210,title,14.5,INK,True)
        page.txt(x,241,units,12.5,SOFT)
        for i, (label, value) in enumerate(zip(LABELS,data[column])):
            y = 286 + i*57
            color = GOLD if i < 2 else TEAL
            if j == 0:
                page.txt(46,y,label,14,INK,True)
            a = page.ax(x,y-7,133,14)
            a.set(xlim=(0,limit),ylim=(0,1))
            a.axis("off")
            a.add_patch(Rectangle((0,0),limit,1,color=GRID))
            a.add_patch(Rectangle((0,0),value,1,color=color))
            page.txt(x+229,y,f"{value:.{decimals}f}",14,INK,True,"right")
    page.rule(46,562,1054)
    page.txt(46,600,"The cloud fit tracks the background better. The early fit tracks the bearing better.",15,INK,True)
    page.txt(46,637,"Speeds are model outputs. Smaller errors mean closer agreement with the measurements.",13.5,SOFT)
    page.txt(46,669,"The cloud comparison uses a fixed layer 2,400 m below the observer and a 120-knot wind.",13.5,SOFT)
    page.save("flights")


if __name__ == "__main__":
    turn()
    shape()
    flights()
    times()
