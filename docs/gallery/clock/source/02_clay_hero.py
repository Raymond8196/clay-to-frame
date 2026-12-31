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
CAMS={'hero':dict(loc=(1.46,-7.64,1.04),target=(.025,0,1.276),lens=26.65,fstop=4),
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
    global brick,sett,grout,water
    brick=sett=grout=water=wall=wood=brass=glass=black=ivory=stone=walnut=mat.plain('study',(.36,.36,.36))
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
def masonry(name,material,rows,axis,at,seed,road=False):
    """Setts and bricks with worn rims, variable crown and individual bedding."""
    rng=np.random.default_rng(seed)
    V,F,K=[],[],[]
    N=20
    # The layers near the joint are recessed to catch a shadow.
    rings=[(.0,-.065),(.0,-.011),(.003,-.004),(.009,0),(.021,.0018),(.034,.0024)] if road else [(.0,-.056),(.0,-.006),(.002,-.002),(.006,0),(.016,.001)]
    for x,y,dx,dy,z in rows:
        k=rng.random()
        hl=len(V)
        u=np.linspace(0,2*pi,N,endpoint=False)+pi/N
        rough=rng.uniform(-1,1,(N,2))
        slope=rng.uniform(-1,1,2)*(.045 if road else .021)
        roll=rng.uniform(-1,1)*.038
        for t,(inset,level) in enumerate(rings):
            a,b=dx/2-inset,dy/2-inset
            power=.44 if road else .215
            w=np.c_[np.cos(u),np.sin(u)]
            w=np.sign(w)*np.abs(w)**power
            xx,yy=(w*[a,b]+rough*(.0045 if road else .0027)+rng.normal(0,.0007,(N,2))).T
            zz=level+slope[0]*xx+slope[1]*yy+z+rng.normal(0,.00145 if road else .00075,N)
            V.extend(np.c_[x+xx-roll*yy,y+yy+roll*xx,zz])
            K.extend([k]*N)
            if t:
                for i in range(N):
                    j=hl+(t-1)*N+i
                    h=hl+(t-1)*N+(i+1)%N
                    F.extend([(j,h,h+N),(j,h+N,j+N)])
        big=len(V)
        V.append((x,y,z+rings[-1][1]+rng.uniform(.0004,.003)))
        K.append(k)
        for i in range(N): F.append((big-N+i,big-N+(i+1)%N,big))
    return put(mesh(name,V,F,material,True,{'unit':K}),at,axis)
def brickwork():
    rng=np.random.default_rng(42)
    for x,y,angle,width in ((1.73,0,0,3.2),(-3.62,0,0,1.14),(-3.47,-8,90,8),(4.32,0,-90,8)):
        rows=[]
        for i in range(54):
            h=.087
            w=.248
            left=0
            while left<width-.055:
                l=w if left>0 or i%2==0 else w*.5
                if width-left<l+.055:l=width-left
                rows.append((left+l/2,(i+.5)*h,l-.010,h-.009,rng.uniform(-.006,.004)))
                left+=l
        masonry('hand fired brick',brick,rows,(90,0,angle),(x+.033*sin(radians(angle)),y-.033*cos(radians(angle)),0),i+int(100*x)%101)
    for x in [-3.19,4.01]:
        box('quoin',wall,x,-.07,2.38,.4,.31,4.76)
        for i in range(22):
            box('boss',stone,x,-.21,.11+.215*i,.42+(.09 if i%2 else 0),.16,.206,.008)
def road():
    rng=np.random.default_rng(854)
    for i in range(16):
        box('curbstone',stone,(i-7)*.59,-.75,.035,.585,.17,.149,.009,(0,0,rng.uniform(-.45,.45)))
    for i in range(2):
        for j in range(19):
            box('flags',stone,(j-8+.5*i)*.516,-.165-.333*i,.048,.511,.327,.124,.006)
    box('base',wall,0,-.35,.0,10,.92,.188)
    rows=[]
    for i in range(36):
        y=-.919-i*.153
        x=-3.52-rng.uniform(0,.24)
        while x<4.51:
            dx=rng.uniform(.18,.273)
            rows.append((x+dx*.5,y,dx-.011,.14))
            x+=dx
    xy=np.array([[x,y,0] for x,y,_,_ in rows])
    # A shallow hollow follows the gutter and crosses the optical path.
    x,y,_=xy.T
    def hollow(cx,cy,sx,sy):
        return np.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)
    deep=hollow(-.23,-3.67,1.88,1.02)+.81*hollow(2,-1.78,1.09,.62)+.60*hollow(-2.3,-1.3,.74,.83)
    z=.008-.042*deep+.015*fbm(xy,1.4,4)+rng.uniform(-.004,.004,len(x))
    masonry('cobbles',sett,[(a,b,c,d,h) for (a,b,c,d),h in zip(rows,z)],(0,0,0),(0,0,0),559,True)
    box('grout',grout,0,-4,-.049,11,8,.082)
    box('_puddle',water,0,-3.54,-.046,10,5.45,.082)
def frame(n,m,x,y,z,w,h,bar,depth,root=None):
    for s in [-1,1]:
        box(n,m,x+s*(w-bar)/2,y,z,bar,depth,h,.0025,p=root)
        box(n,m,x,y,z+s*(h-bar)/2,w-2*bar,depth,bar,.0025,p=root)
def cornice(x,y,z,w,d,m,steps,root=None):
    for h,extra,material in steps:
        box('profile',m if material is None else material,x,y,z+h/2,w+extra,d+extra,h,min(.009,h*.4),p=root)
        z+=h
def trim():
    cornice(-.38,-.01,3.72,4.31,.44,wood,[(.04,.01,None),(.026,.08,brass),(.043,.12,None),(.074,.197,None),(.024,.26,black)])
    cornice(-.38,-.01,3.29,4.27,.38,wood,[(.021,.017,brass),(.032,.05,None),(.036,.11,None)])
    frame('fascia edge',brass,-.38,-.192,3.548,4.16,.305,.009,.021)
    for x in [-2.4,.36,1.64]:
        for s in [-1,1]:box('reed',wood,x+s*.068,-.181,1.87,.035,.059,2.75)
        for t in [-1,0,1]:box('flute',brass,x+t*.031,-.174,1.88,.006,.013,2.65)
        box('pedestal',wood,x,-.05,.27,.244,.42,.36,.009)
        cornice(x,-.05,.43,.23,.40,wood,[(.044,.03,None),(.023,.065,None),(.02,.06,brass),(.035,.0,None)])
        cornice(x,-.05,3.12,.207,.35,wood,[(.026,0,None),(.02,.014,brass),(.095,.053,None),(.046,.098,None)])
        disk('rosette',brass,x,-.255,3.21,.035,.018)
    cornice(X,-.045,.63,2.59,.33,wood,[(.037,.01,None),(.02,.04,brass),(.056,.08,None)])
    for i in range(3):
        x=X+(i-1)*.815
        frame('raised panel',wood,x,-.188,.388,.757,.359,.029,.049)
        frame('inlay',brass,x,-.192,.388,.694,.295,.008,.019)
        box('centre panel',wood,x,-.18,.388,.64,.25,.026,.008)
    box('plinth',wood,X,-.047,.16,2.59,.36,.10)
    # Fanlight glazing bars and rings deliberately clear the dial faces.
    for r,w,d,y,m in [(R-.025,.032,.094,-.066,brass),(R-.061,.039,.12,-.016,wood),(.59,.03,.05,-.01,wood),(.558,.013,.034,-.01,brass),(.216,.032,.052,-.01,wood)]:
        fan('tracery',m,X,y+d/2,Z,r,w,d)
    for s in [-1,1]:
        for xx,w,m in [(R-.016,.033,brass),(R-.043,.035,wood),(.955,.038,wood)]:
            box('mullion',m,X+s*xx,-.058,1.31,w,.08,1.265)
    for t in np.linspace(pi/8,pi*7/8,7):
        curve('fan',wood,[(X+rr*cos(t),-.032,Z+rr*sin(t)) for rr in (.23,1.25)],.014)
    box('springer',wood,X,-.081,Z,R*2,.107,.071)
    box('gold leaf',brass,X,-.14,Z,R*2,.012,.009)
    for s in (-1,1):
        for i in range(3):
            x=X+s*(.345+.293*i)
            disk('medallion',brass,x,-.08,Z+.396,.035,.024)
    for x in (D-.25,D+.25):
        frame('door panel',wood,x,.006,.386,.35,.31,.027,.047)
    frame('reveal',wood,D,.05,1.56,.93,1.96,.052,.125)
    box('kick',brass,D,-.021,.228,1.055,.013,.076)
    for z in [1.96,2.335,2.988]:
        box('sash',wood,D,.029,z,1.081,.084,.033)
    for x in [D-.228,D+.228]:box('glazing bar',wood,x,.03,2.227,.03,.082,2.23)
    box('escutcheon',brass,D-.485,-.028,1.124,.083,.028,.368)
    curve('handle',brass,[(D-.49,y,z) for y,z in fillet([(-.04,1.0),(-.112,1.0,.025),(-.112,1.26,.025),(-.04,1.26)])],.014)
    for x in [-2.8,3.75]:
        curve('drainpipe',black,[(x,-.18,.10),(x,-.118,.25),(x,-.118,5)],.063)
        for j in range(4):
            disk('coupling',black,x,-.118,.36+1.15*j,.078,.091,rot=(0,0,0))
            box('clip',black,x,-.067,.37+1.15*j,.29,.114,.045)
    box('side return',wall,-2.47,1.68,1.69,.17,3.48,3.39)
    box('side return',wall,1.79,1.68,1.69,.17,3.48,3.39)
    for k in range(6):
        box('shelf',walnut,-.4,2.9,.34+.46*k,4.11,.63,.049)
    for j in range(6):
        box('partition',walnut,-2.44+.825*j,2.89,1.75,.045,.614,3.23)
    # Prevent the rectangular top of the window from projecting through the spandrel.
    for x in [-3.28,3.97]:
        box('string course',stone,x,-.074,3.78,1.89 if x<0 else 4.4,.25,.19,.01)
def light_clay():
    for l in bpy.data.objects:
        if l.type=='LIGHT': l.hide_render=True
    rig.world(lambda *a:((.51,.51,.51),.55))
    rig.area((-1.4,-3.3,5.8),(0,0,0),(3,2),430)
    rig.area((2,-5.1,2.4),(0,0,0),(4,4),120)
    rig.area((0,1.4,3.2),(0,1,0),(3,1.4),110)
def build():
    colours()
    building()
    brickwork()
    trim()
    timepiece()
    display()
    bicycle()
    road()
