"""V X/Z původní S průřezy, v Y/Z přímý střed s hladkými konci."""
from pathlib import Path
from runpy import run_path


DIR=Path(__file__).resolve().parent.parent
LOWER=(564.,4.)
UPPER=(733.,32.)
END_BLEND=(UPPER[0]-LOWER[0])/16


def rise(distance):
    # Match the end tongue with zero slope/curvature and match the chord's
    # position, slope and curvature at the other end of the transition.
    if distance<=0:return 0.
    if distance>=END_BLEND:return distance
    t=distance/END_BLEND
    return END_BLEND*t**3*(6+t*(-8+3*t))


def sagittal_y(z):
    a,y0=LOWER;b,y1=UPPER
    station=rise(z-a) if z<=(a+b)/2 else (b-a)-rise(b-z)
    return y0+(y1-y0)*station/(b-a)


if __name__=="__main__":
    run_path(str(DIR/"skripty/osazena-strana.py"))["build"](output_path=DIR/"archiv/stehno-esicko.blend",thigh_y=sagittal_y)
