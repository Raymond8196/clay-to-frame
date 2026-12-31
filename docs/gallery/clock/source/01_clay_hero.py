# SPDX-License-Identifier: GPL-3.0-or-later
"""Le Passage · a rainy evening at a clockmaker's shop. All dimensions in metres."""
import math, numpy as np, bpy
from math import pi,sin,cos,radians
from kit.geo import *
from kit import mat,rig

LESSON_TAGS=('architecture','paving','vegetation','lettering','lighting','rain','glass','focus','wood','paint','reproducibility')
SIZES={'barrel':(1,1,.25),'front tyre':(.69,.69,.045),'door rail':(1.05,.10,.42)}
CONTACT={'front tyre':.11,'rear tyre':.11,'bracket base':.76}
MUST_SEE={'hero':('barrel','long hand','front tyre','rear tyre','bracket base','architrave'),'macro':('long hand','short hand')}
CLAY_HIDE=('_glass','_puddle','_drops')
CAMS={'hero':dict(loc=(1.46,-7.64,1.04),target=(0,0,1.20),lens=27.5,fstop=4),
      'macro':dict(loc=(-.91,-3.72,2.40),target=(-2.68,-1.54,2.48),lens=47,fstop=5)}
REVIEW_REGIONS={'hero':{'clock':(.04,.095,.34,.55),'shop':(.20,.08,.61,.65),'bicycle':(.60,.35,.96,.78),'street':(.04,.715,.96,1)}}
DEVELOP=dict(ev=0,bloom=.22,vig=.2,grain=.018)
BOUNCES=5
X,Z,R=-1.02,1.94,1.29
C=(-2.68,-1.54,2.48)
D=.995

def box(n,m,x,y,z,w,d,h,b=.005,rot=(0,0,0),p=None):
    return put(rbox(n,(w,d,h),m,b,2),(x,y,z),rot,parent=p)
def group(n,pos,rot=(0,0,0),p=None,scale=None):
    return put(link(bpy.data.objects.new(n,None)),pos,rot,scale,p)
def disk(n,m,x,y,z,r,d,p=None,rot=(90,0,0),be=.003):
    return put(lathe(n,[(.00001,-d/2),(r,-d/2,be),(r,d/2,be),(.00001,d/2)],m,96),(x,y,z),rot,parent=p)
def curve(n,m,path,r,p=None,seg=10):
    return put(tube(n,path,r,m,seg,False),parent=p)
def circle(n,m,x,y,z,r,t,p=None,a=0,b=360):
    return curve(n,m,[(x+r*cos(u),y,z+r*sin(u)) for u in np.linspace(radians(a),radians(b),97)],t,p,14)
def fan(n,m,x,y,z,r,w,d,a=0,b=180):
    pts=[(rr*cos(t),rr*sin(t)) for rr,l,h in ((r,a,b),(r+w,b,a)) for t in np.linspace(radians(l),radians(h),65)]
    return put(extrude(n,pts,d,m,min(w*.11,.004),2),(x,y,z),(90,0,0))
def colours():
    global wall,wood,brass,glass,black,ivory,stone,walnut
    wall=wood=brass=glass=black=ivory=stone=walnut=mat.plain('study',(.36,.36,.36))
def building():
    box('back wall',wall,0,3.4,2,11,.21,7)
    box('ceiling',wall,0,1.75,3.48,10,3.55,.18)
    box('floor',wood,0,1.7,0,10,3.5,.31)
    box('left wall',wall,-4.05,.35,3,3.12,.7,7)
    box('right wall',wall,3.8,.35,3,4.14,.7,7)
    box('upper',wall,0,.35,5.9,10,.68,4.4)
    for u in (-3.65,4.5):
        box('passage',wall,u,-3.5,4,.36,8,9)
    for x in [-2.40,.36,1.64]:
        box('post',wood,x,0,1.76,.18,.34,3.48)
    box('fascia',wood,-.38,0,3.55,4.32,.37,.46)
    box('sill',wood,X,0,.33,2*R,.35,.66)
    box('display',walnut,X,.35,.46,2*R+.01,.61,.60)
    box('_glass display',glass,X,.02,1.94,2*R+.01,.009,2.63,.001)
    fan('architrave',wood,X,.12,Z,R,.11,.27)
    for s in (-1,1):
        pts=[(s*R*cos(t),R*sin(t)) for t in np.linspace(0,pi/2,61)]+[(0,1.44),(s*R,1.44)]
        put(extrude('spandrel',pts,.18,wood,.002),(X,.14,Z),(90,0,0))
    box('door rail',wood,D,.065,.39,1.05,.10,.42)
    box('door lintel',wood,D,.06,2.62,1.15,.15,.16)
    for s in (-1,1):
        box('stile',wood,D+s*.49,.06,1.42,.12,.15,2.41)
    box('_glass door',glass,D,.099,1.94,1.06,.008,2.86)
    box('step',stone,D,-.14,.15,1.42,.68,.08)
def timepiece():
    root=group('station clock',C,(0,0,52))
    disk('barrel',brass,0,0,0,.5,.25,root,be=.028)
    for s in (0,180):
        g=group('dial',(0,0,0),(0,0,s),root)
        disk('porcelain',ivory,0,-.131,0,.434,.018,g)
        circle('bezel',brass,0,-.14,0,.45,.027,g)
        for a,l,n,y in ((60,.37,'long hand',-.163),(305,.258,'short hand',-.182)):
            box(n,black,sin(radians(a))*l/2,y,cos(radians(a))*l/2,.032,.015,l,.004,(0,a,0),g)
    box('bracket',black,-2.9,C[1],3.17,1.19,.074,.074)
    box('stem',brass,C[0],C[1],3.04,.067,.067,.23)
def display():
    for x,w,h in [(-1.81,.47,.40),(-1.05,.55,.65),(-.27,.5,.46)]:
        box('bracket base',walnut,x,.32,.799,w+.05,.27,.078)
        box('case',walnut,x,.32,.83+h/2,w,.235,h)
        disk('display face',ivory,x,.185,.80+h*.62,w*.35,.044)
def bicycle():
    g=group('roadster',(2.88,-.445,.11),(-11,0,-3))
    for i,x in enumerate([-.54,.54]):
        circle(('front tyre','rear tyre')[i],black,x,0,.345,.322,.023,g)
    a=(-.54,0,.345); b=(-.365,0,.818); c=(.15,0,.29); d=(.285,0,.842); e=(.54,0,.345)
    for i,j in ((a,b),(b,c),(c,d),(b,d),(e,c),(d,e),(b,(-.313,0,.992)),(d,(.3,0,.936))):
        curve('frame',black,[i,j],.019,g)
    box('saddle',walnut,.277,0,.955,.26,.15,.064,.03,p=g)
    curve('handlebars',brass,[(-.304,-.26,.996),(-.304,.26,.996)],.02,g)
def road():
    box('pavement',stone,0,-.343,.055,10,.8,.11)
    box('lane',stone,0,-4,-.05,11,9,.1)
def light_clay():
    for l in bpy.data.objects:
        if l.type=='LIGHT': l.hide_render=True
    rig.world(lambda *a:((.51,.51,.51),.94))
    rig.area((-1.4,-3.3,5.8),(0,0,0),(3,2),430)
    rig.area((2,-5.1,2.4),(0,0,0),(4,4),120)
    rig.area((0,1.4,3.2),(0,1,0),(3,1.4),110)
def build():
    colours()
    building()
    timepiece()
    display()
    bicycle()
    road()
