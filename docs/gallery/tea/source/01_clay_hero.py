"""Morning service, first clay massing in metres."""
import numpy as np
from kit import mat, rig
from kit.geo import lathe, put, rbox, tube

ASPECT = 3/2
SIZES = {"pot": (.17,.17,.108), "cup": (.082,.082,.052)}
CONTACT = {"pot": 0., "napkin": 0., "cup": .006}
MUST_SEE = {"hero": ("pot","lid","handle","spout","cup","napkin"), "macro": ("cup","napkin")}
LESSON_TAGS = ("ceramic","cloth","wood","glass","lighting","product")
CLAY_HIDE = ("_tea",)
CAMS = {
    "hero": dict(loc=(0,-.725,.361),target=(0,0,.058),lens=72,fstop=9.,focus=(0,-.045,.069)),
    "macro": dict(loc=(.112,-.338,.176),target=(.08,-.077,.039),lens=68,fstop=11.),
}
DEVELOP = dict(ev=0., grain=.012, bloom=.16,vig=.22)
REVIEW_REGIONS = {"hero":{
    "Loop and left seam": (0,.11,.38,.69),
    "Lid and spout": (.26,0,.89,.52),
    "Throwing, foot and grain": (0,.39,.67,1),
    "Cup, tea, linen and table": (.51,.43,1,1),
}}
P = (-.031,.029,0)
A = (0,0,-22)
C = (.086,-.081,.006)
N = (.113,-.086,0)
R = (0,0,23)

def stage():
    put(rbox("oak",(1.8,1.8,.035),None), (0,.12,-.0175))
    rig.room(s=.35)
    rig.area((-.59,.29,.49), (0,0,.06),(.46,.64), 12,(1,.915,.81))
    rig.area((.55,-.4,.44), (0,0,.06),(.5,.7), 1.5,(.82,.9,1))

def build():
    stage()
    put(lathe("pot",[(.00001,0),(.047,0),(.08,.03,.016),(.086,.063,.03),(.071,.09,.02),(.046,.108),(.00001,.108)],None),P,A)
    put(lathe("lid",[(.00001,.108),(.046,.108),(.035,.117),(.009,.125),(.013,.144),(.00001,.144)],None),P,A)
    t=np.linspace(-1.7,1.7,50)
    put(tube("handle",np.stack([-.072-.057*np.cos(t),t*0,.066+.04*np.sin(t)],1),.008,None),P,A)
    put(tube("spout",[(.064,0,.047),(.11,0,.069),(.149,0,.12)],[.025,.017,.010],None),P,A)
    put(lathe("cup",[(.00001,0),(.024,0),(.041,.052),(.038,.052),(.022,.005),(.00001,.005)],None),C)
    put(rbox("napkin",(.245,.154,.006),None,.002),(*N[:2],.003),R)
