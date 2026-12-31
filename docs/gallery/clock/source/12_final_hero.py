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
REVIEW_REGIONS={'hero':{'clock':(.06,.042,.277,.43),'shop':(.236,.044,.662,.672),'bicycle':(.645,.258,.979,.786),'street':(.032,.705,.983,1)}}
DEVELOP=dict(ev=.42,bloom=.286,vig=.198,grain=.024)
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
def masonry_mat(name,dark,light,rough,wet=False):
    m,t,o=mat.new(name)
    co=t.pos()
    x,y,z=t.xyz(co)
    unit=t.attr('unit')
    f=t.noise(co,6,6,.67,.31)
    broad=t.noise(t.scale(co,(1.1,1.22,.46)),1.68,5,.56,.52)
    micro=t.noise(co,117,4,.63)
    chips=t.noise(co,42,6,.73)
    muddy=t.m('ADD',t.mul(unit,.63),t.mul(f,.37))
    col=t.mix(t.rng(muddy,.115,.89),dark,light)
    col=t.tone(col,.89,co,34,.44,1.51)
    col=t.mix(t.rng(broad,.32,.57,.71,.04),col,(.015,.014,.011))
    if name=='kiln brick':
        soot=t.rng(t.noise(t.scale(co,(6.2,6.2,.76)),1.2,6,.68),.34,.706,.07,.726)
        col=t.mix(t.mul(soot,t.rng(z,.13,2.2,1,.223)),col,(.011,.014,.008))
    col=t.mix(t.rng(z,.12,.91,.56,.0),col,(.017,.024,.015)) if not wet else col
    col=t.mix(t.rng(micro,.30,.72,.41,0),col,(.013,.012,.008))
    b=t.bump(micro,.29,.00169)
    b=t.bump(chips,.38,.008,b)
    b=t.bump(f,.25,.017,b)
    r=t.rng(f,.32,.67,rough-.122,rough+.137)
    mat.fin(t,o,col,r,b,Coat_Weight=.31 if wet else .043,Coat_Roughness=.118 if wet else .3)
    return m
def water_mat():
    m,t,o=mat.new('standing rain')
    p=t.pos()
    ripple=t.noise(t.scale(p,(1,2.9,.7)),4.0,4,.54)
    n=t.bump(ripple,.41,.003)
    # Last drips from the overhanging eaves.
    for cx,cy,radius in [(-.89,-3.612,.157),(.771,-3.153,.169),(1.142,-4.058,.222)]:
        d=t('VectorMath',{0:p,1:(cx,cy,-.005)},operation='DISTANCE').outputs['Value']
        rings=t.mul(t.rng(d,radius*.21,radius,1,0),t.m('SINE',t.mul(d,162)))
        n=t.bump(rings,.37,.00186,n)
    b=mat.fin(t,o,(.89,.94,.96),t.rng(t.noise(p,7,4),.24,.76,.017,.089),n,Transmission_Weight=1,IOR=1.337)
    tr=t('BsdfTransparent',{0:(.96,.97,.93,1)})
    ray=t('LightPath').outputs
    mix=t('MixShader',{0:t.m('MAXIMUM',ray['Is Diffuse Ray'],ray['Is Shadow Ray']),1:b.outputs[0],2:tr.outputs[0]})
    t.l.new(mix.outputs[0],o.inputs[0])
    return m
def glow(name,c,ev):
    m,t,o=mat.new(name)
    n=t('Emission',{'Color':(*c,1),'Strength':ev})
    t.l.new(n.outputs[0],o.inputs[0])
    return m
def colours():
    global wall,wood,brass,glass,black,ivory,stone,walnut,brick,sett,grout,water
    global ebony,rubber,saddle,chrome,enamel,globe,porcelain,ink,leaves
    brick=masonry_mat('kiln brick',(.084,.032,.019),(.46,.162,.061),.58)
    sett=masonry_mat('porphyry',(.018,.024,.026),(.173,.157,.138),.216,True)
    wall=masonry_mat('limewash',(.294,.222,.146),(.538,.42,.28),.79)
    stone=masonry_mat('lintels',(.192,.15,.095),(.4,.37,.29),.49)
    grout=masonry_mat('river silt',(.021,.024,.02),(.108,.102,.085),.45,True)
    wood=mat.painted('bottle green',(.012,.065,.052),(.18,.107,.036),.365,.7,.003,3)
    walnut=mat.wood('burr walnut',(.06,.016,.004),(.29,.089,.022),.3,axis=2)
    ebony=mat.wood('ebonised walnut',(.008,.004,.002),(.077,.031,.019),.29)
    enamel=mat.painted('bicycle',(.016,.032,.038),(.24,.16,.069),.244,.38,.0012,1)
    black=mat.plain('soft black',(.009,.009,.009),.34)
    ink=mat.plain('lamp black',(.002,.002,.002),.64)
    ivory=mat.plain('ivory',(.775,.661,.474),.32)
    porcelain=mat.plain('cream enamel',(.864,.733,.464),.27,Emission_Color=(1,.642,.31,1),Emission_Strength=.44)
    brass=mat.metal('patinated brass',(.867,.472,.135),.241,dirt=.84,s=4)
    chrome=mat.metal('nickel',(.502,.475,.391),.285,s=1.3)
    rubber=mat.plain('gum',(.42,.258,.144),.56)
    saddle=mat.wood('saddle',(.068,.021,.008),(.284,.072,.016),.44)
    glass=mat.clear('mouth blown',(.990,.996,.981),1.34,.67,.97)
    water=water_mat()
    globe=glow('opal glow',(1.0,.394,.096),10.8)
def lighting():
    rig.world(lambda *a:((.069,.257,.731),1.24))
    cool=(.234,.495,1.)
    warm=(1,.381,.087)
    # Cool diffuse skylight and reflected glow in the narrow passage.
    rig.area((-1.59,-3,6.27),(1,-.45,.58),(4.7,5.5),325,cool)
    rig.area((2.11,-5.42,2.96),(.21,0,1.62),(4.7,4.2),147,(.298,.51,1.))
    rig.area((-1.88,-2.6,3.74),C,(.5,1.24),13,(1,.547,.204),visible=False)
    # Window display strip and spill.
    rig.area((X,.064,1.785),(X,.328,1.095),(2.34,.116),70,(1,.517,.168),visible=False)
    rig.area((X,.852,1.027),(X,2.3,1.422),(2.11,.32),22,(1,.465,.118),visible=False)
    rig.area((.845,.614,2.961),(.613,1.911,.937),(.638,.355),29,warm)
    rig.area((3.816,-1.17,1.881),(2.533,-.14,.34),(.615,1.56),10,(.385,.622,1.))
    rig.area((-3.197,-2.033,3.539),(-2.793,-1.433,.213),(.32,2.11),33,cool)
    rig.area((.745,-.859,4.022),(.481,.0,3.422),(1.839,.198),17,(1,.581,.243))
    
    rig.area((X,-.08,1.48),(X,-2,-.13),(2.35,1.39),79,warm,visible=False)
    rig.area((.98,.045,1.67),(.97,-1.7,.05),(.81,1.76),34,warm,visible=False)
    rig.area((-.5,1.19,2.89),(-.38,2.94,1.44),(2.76,.46),28,warm)
    rig.area((-.48,1.75,2.24),(-1.96,1.9,1.73),(.84,1.38),9,warm)
    for x,y,z in [(-1.775,1.21,2.301),(.905,1.04,2.557),(-.656,1.41,2.57)]:
        curve('cord',black,[(x,y,z),(x,y,3.45)],.007)
        disk('socket',brass,x,y,z+.136,.048,.087,rot=(0,0,0))
        p=[(.001,-.115),(.062,-.105,.015),(.122,-.069,.045),(.139,.022,.074),(.118,.072,.023),(.056,.101,.019),(.049,.127),(.001,.132)]
        put(lathe('opal',p,globe,64),(x,y,z))
        put(lathe('shade',[(.179,.083),(.18,.091),(.143,.123),(.057,.134),(.034,.176),(.024,.182)],brass,64),(x,y,z))
        rig.area((x,y,z-.145),(x,y,.628),(.29,.29),8,warm,visible=False)
    rig.area((-2.44,-.877,2.64),(-2.85,-.16,.244),(.272,.762),6,(.362,.568,1.),visible=False)
    rig.area((-2.3,-.265,1.338),(-2.736,-.43,.41),(.321,1.15),4,warm,visible=False)
    # Exterior gas lantern.
    x,y,z=2.296,-.435,2.262
    box('sconce',black,x,-.103,z+.287,.137,.16,.403)
    curve('bracket',black,[(x,-.101,z+.471),(x,y,z+.471),(x,y,z+.292)],.021)
    for h,r,m in [(-.247,.144,black),(-.212,.166,brass),(.19,.179,black),(.213,.189,brass)]:
        disk('eave',m,x,y,z+h,r,.038,rot=(0,0,0))
    put(lathe('bonnet',[(.215,.216),(.212,.238),(.179,.237),(.118,.266),(.066,.319),(.037,.369),(.006,.375)],black,8),(x,y,z))
    put(lathe('illuminated glass',[(.001,-.216),(.118,-.204),(.153,.198),(.001,.196)],globe,8),(x,y,z))
    for a in np.arange(8)*pi/4+pi/8:
        curve('rib',black,[(x+r*cos(a),y+r*sin(a),z+h) for r,h in [(.13,-.219),(.163,.196)]],.01)
    rig.area((x,y+.18,z),(x,0,z-.222),(.266,.309),11,warm,visible=False)
    rig.area((x,y,z-.277),(x+.42,y,.08),(.376,.279),21,warm,visible=False)
def building():
    box('back wall',wall,0,3.4,2,11,.21,7)
    box('ceiling',wall,0,1.75,3.48,10,3.55,.18)
    box('floor',wood,-.4,1.761,0,4.27,3.50,.31)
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
def glyphs(label,m,pt,size,p=None,rot=(90,0,0),spacing=1.0):
    o=put(text(label,size,m,.00072),pt,rot,parent=p)
    o.data.space_character=spacing
    return o
def dial(g,large=False,mark=0):
    # Coordinates expressed in metres on a 1 m clock, nested groups handle scale.
    disk('porcelain',porcelain if large else ivory,0,-.131,0,.434,.018,g)
    circle('bezel',brass,0,-.14,0,.45,.027,g)
    for r,t,y,m in [(.476,.008,-.147,brass),(.422,.008,-.15,black),(.413,.005,-.147,brass),(.394,.0026,-.142,black),(.349,.0024,-.142,black),(.237,.0022,-.142,brass),(.228,.0022,-.142,black)]:
        circle('chapter',m,0,y,0,r,t,g)
    for i in range(60):
        a=i*pi/30
        s,c=sin(a),cos(a)
        if i%5:
            box('minute',black,.371*s,-.144,.371*c,.005,.002,.028,.0005,(0,6*i,0),g)
        else:
            box('index',black,.371*s,-.144,.371*c,.016,.004,.041,.001,(0,6*i,0),g)
            k=i//5
            r=.29 if k in (10,11,0) else .296
            num=glyphs(str(k or 12),ink,(r*s,-.144,r*c),.108,g)
            num.scale.x=.944 if k in (10,11,0) else 1
    glyphs('L A U R E N T',black,(0,-.144,.118),.032,g)
    glyphs('PARIS',black,(0,-.144,.082),.024,g)
    for a,l,n,y,w in ((60,.386,'long hand',-.161,.0135),(305,.251,'short hand',-.181,.02)):
        if not large:
            a=(a+mark*30 if a==305 else a+mark*36)
        edge=[(0,l),(w*1.23,l*.78),(w*.68,l*.62),(w*.68,l*.43),(w*1.19,l*.32),(w*.55,l*.19),(w,0),(w*.4,-.062),(w*1.25,-.085),(0,-.108)]
        if n=='long hand':
            edge=[(0,l),(.008,.344),(.006,.271),(.016,.209),(.006,.144),(.013,.108),(.007,.06),(.009,0),(.006,-.051),(.014,-.076),(0,-.096)]
        pts=edge+[(-x,z) for x,z in edge[-2:0:-1]]
        # Extrude along negative local y and rotate the pointer in the dial plane.
        h=group('arbor',(0,y,0),(0,a,0),g)
        put(extrude(n,pts,.009,ink,.0012),(0,0,0),(90,0,0),parent=h)
        if large:disk('piercing',brass,0,-.01,.209 if n=='long hand' else l*.77,.007,.003,h)
    disk('retaining nut',black,0,-.185,0,.034,.042,g)
    disk('boss',brass,0,-.209,0,.020,.013,g)
    disk('pin',black,0,-.216,0,.006,.006,g)
def crystal(g):
    # Thin weather glass seated just inside the rim. Shadow rays pass through.
    m,t,o=mat.new('convex crystal')
    clear=t('BsdfTransparent',{0:(.995,.999,1,1)})
    p=mat.fin(t,o,(.196,.296,.41),t.rng(t.noise(t.obj(),37),.43,.65,.074,.143),Metallic=.68)
    f=t.mul(t('Fresnel',{'IOR':1.42}).outputs[0],.85)
    q=t('MixShader',{0:f,1:clear.outputs[0],2:p.outputs[0]})
    t.l.new(q.outputs[0],o.inputs[0])
    profile=[(.000001,.237)]+[(.421*u,.237-.073*u**2) for u in np.linspace(.025,1,40)]
    put(lathe('_glass crystal',profile[::-1],m,96),(0,0,0),(90,0,0),parent=g)
    rng=np.random.default_rng(113)
    vv,ff=[],[]
    a=np.arange(12)*pi/6
    for i in range(725):
        radius=.413*rng.random()**.21
        angle=rng.uniform(0,2*pi)
        x,z=radius*cos(angle),radius*sin(angle)
        if z<0 and rng.random()<.46:continue
        if radius<.28 and rng.random()<.81:continue
        w=rng.uniform(.00061,.0041)
        if i%30==0:w*=1.81
        v=w*rng.uniform(.82,1.516)
        rr=np.array([.01,.579,.865,1,.64,.01])[:,None]
        h=np.array([-.44,-.344,-.21,0,.15,.27])[:,None]
        X=x+w*rr*np.cos(a)
        Z=z+v*rr*np.sin(a)
        Y=-.237+.073*(X**2+Z**2)/.421**2+h*w
        ff.extend(gridf(12,6,len(vv),True))
        vv.extend(np.stack((X,Y,Z),2).reshape(-1,3))
    put(mesh('_drops beads',vv,ff,glass),parent=g)
    for i in range(8):
        a=(i+.5)*pi/4
        x,z=.452*sin(a),.452*cos(a)
        disk('bolt head',brass,x,-.168,z,.008,.007,g,be=.0012)
        box('slot',black,x,-.172,z,.0018,.001,.012,.0003,(0,rng.random()*180,0),g)

def timepiece():
    root=group('station clock',C,(0,0,59))
    disk('barrel',brass,0,0,0,.5,.25,root,be=.028)
    for s in (0,180):
        g=group('dial',(0,0,0),(0,0,s),root)
        dial(g,True)
        crystal(g)
        for y,r,t,m in ((-.055,.50,.011,black),(-.072,.507,.009,brass),(-.111,.496,.014,brass),(-.01,.502,.006,brass)):
            circle('case moulding',m,0,y,0,r,t,g)
    for i in range(18):
        a=i*pi/9
        disk('stud',brass,.50*sin(a),0,.50*cos(a),.021,.015,root,(0,i*20,0))
    x,y,z=C
    box('bracket',black,-2.9,y,3.17,1.24,.074,.074)
    box('bolt plate',black,-3.407,y,2.925,.083,.205,.87,.019)
    for i in range(5):
        disk('bolt',brass,-3.354,y,2.62+.158*i,.03,.026,rot=(0,90,0))
    for a in [0,.09]:
        curve('crown',black,[(-3.4+.58*t,y,2.72+a+.43*(1-(1-t)**3)) for t in np.linspace(0,1,36)],.018)
    for i in [0,1]:
        curve('scroll',black,[(cx+r*cos(a),y,cz+r*sin(a)) for a,r in zip(np.linspace(-pi/2,pi*2.5,63),np.linspace(.147,.02,63)) for cx,cz in [(-3.154+.288*i,3.343)]],.015)
    for dz,rad,h in [(0,.061,.236),(.017,.095,.036),(-.079,.083,.024),(.185,.054,.085),(.235,.035,.045)]:
        disk('stem',brass,x,y,3.074+dz,rad,h,rot=(0,0,0))
    disk('finial',brass,-2.275,y,3.17,.064,.127,rot=(0,90,0),be=.052)
def display():
    for k,(x,w,h) in enumerate([(-1.82,.48,.38),(-1.05,.57,.61),(-.27,.464,.45)]):
        g=group('mantel',(x,.309,.76),(0,0,[10,5,-4][k]))
        m=[walnut,ebony,wood][k]
        box('bracket base',m,0,0,.02,w+.03,.277,.04,.007,p=g)
        cornice(0,0,.04,w-.038,.232,m,[(.019,.025,brass),(.033,0,None),(.016,.017,None)],g)
        if k==0:
            # Tambour clock with drawn-out shoulders.
            profile=[(-.266,.093),(-.265,.142),(-.213,.156),(-.19,.18)]+[(.18*cos(a),.26+.18*sin(a)) for a in np.linspace(pi,0,49)]+[(.19,.18),(.213,.156),(.265,.142),(.266,.093)]
            put(extrude('tambour',profile,.19,m,.006),(0,.095,0),(90,0,0),parent=g)
            z=.253
            radius=.161
        elif k==1:
            box('temple',m,0,0,.363,.419,.196,.524,.007,p=g)
            for s in (-1,1):
                for t in [-1,1]:
                    pts=[(.002,.104),(.033,.104),(.034,.132),(.027,.135),(.022,.151),(.025,.537),(.034,.56),(.034,.589),(.001,.589)]
                    put(lathe('column',pts,brass,40),(s*.23,t*.094,0),parent=g)
            cornice(0,0,.59,.476,.212,m,[(.029,.01,None),(.017,.032,brass),(.028,.064,None)],g)
            put(extrude('pediment',[(-.247,0),(0,.119),(.247,0)],.228,m,.006),(0,.114,.659),(90,0,0),parent=g)
            for s in [-1,1]:curve('rake',brass,[(0,-.12,.772),(.24*s,-.12,.661)],.009,g)
            disk('leaf',brass,0,-.117,.702,.03,.018,g)
            z=.372
            radius=.203
        else:
            box('carriage',m,0,0,.31,.363,.189,.425,.016,p=g)
            cornice(0,0,.49,.379,.212,m,[(.017,0,brass),(.024,.02,None),(.019,0,None),(.025,-.065,None)],g)
            circle('bail',brass,0,0,.573,.075,.011,g,0,180)
            for s in (-1,1):
                for dx in [.147,.163]:box('gilt',brass,s*dx,-.101,.294,.009,.012,.34,.003,p=g)
            z=.307
            radius=.149
        face=group('movement',(0,-.097,z),(0,0,0),g,2*radius)
        disk('cover',brass,0,0,0,.49,.238,face)
        dial(face,False,[-1,0,2][k])
def bicycle():
    g=group('roadster',(2.88,-.504,.11),(-11,0,-3))
    def rod(a,b,r=.012,m=enamel):
        curve('frame',m,[a,b],r,g)
    for i,x in enumerate([-.54,.54]):
        circle(('front tyre','rear tyre')[i],black,x,0,.345,.322,.023,g)
        circle('cream sidewall',rubber,x,-.019,.345,.315,.007,g)
        circle('rim',chrome,x,0,.345,.293,.012,g)
        disk('hub',chrome,x,0,.345,.031,.144,g)
        disk('nut',brass,x,-.073,.345,.016,.021,g)
        for j in range(32):
            a=j*pi/16
            rod((x+.024*cos(a+.86),.042*(-1)**j,.345+.024*sin(a+.86)),(x+.29*cos(a),0,.345+.29*sin(a)),.0019,chrome)
        lo,hi=[(14,193),(-10,168)][i]
        for j in [-1,0,1]:
            circle('mudguard',enamel,x,.015*j,.345,.365-.004*abs(j),.011,g,lo,hi)
        for j in [lo+5,hi-4]:
            rod((x,-.055,.345),(x+.36*cos(radians(j)),-.02,.345+.36*sin(radians(j))),.0036,chrome)
    b=(-.365,0,.818); c=(.135,0,.291); d=(.285,0,.822)
    for e,f,r in [(b,(-.412,0,.661),.023),((-.41,0,.664),c,.018),(c,d,.017),(b,d,.016)]:
        rod(e,f,r)
    for t in [-1,1]:
        for pt in (c,d):rod((.54,.052*t,.345),pt,.009)
        curve('fork',enamel,[(-.54,.05*t,.345),(-.49,.05*t,.401),(-.414,.04*t,.652),(-.41,0,.667)],[.008,.011,.017,.017],g)
        rod((-.322,0,1.0),(-.322,t*.249,1.00),.013,chrome)
        rod((-.322,t*.249,1.00),(-.193,t*.249,1.015),.02,walnut)
        rod((-.322,t*.245,.996),(-.318,t*.245,.95),.009,black)
        rod((-.318,t*.245,.95),(-.209,t*.246,.958),.006,chrome)
        curve('cable',black,[(-.309,t*.244,.954),(-.46,t*.15,.899),(-.464,t*.061,.754),(-.412,t*.03,.704)],.003,g)
    for a,b in ((d,(.322,0,.944)),((-.365,0,.811),(-.322,0,1.00))):
        rod(a,b,.015,chrome)
    # Chain and solid leather saddle.
    for x,z,r in [(.54,.345,.047),(.135,.291,.112)]:
        for dr in [.0,-.01]:circle('chainring',chrome,x,-.067,z,r+dr,.006,g)
        if x!=.54:
            for a in np.linspace(0,2*pi,6):rod((x,-.066,z),(x+r*cos(a),-.066,z+r*sin(a)),.008,chrome)
    for t in (-1,1):
        rod((.135,-.068,.291+t*.112),(.54,-.068,.345+t*.047),.006,black)
        rod((.135,t*.076,.291),(.135+t*.137,t*.076,.291+t*.103),.012,chrome)
        box('pedal',black,.135+t*.137,t*.134,.291+t*.103,.086,.117,.023,.004,p=g)
    disk('crank',chrome,.135,0,.291,.035,.181,g)
    path=outline([(-.14,-.024,.01),(-.024,-.049,.04),(.086,-.101,.04),(.129,-.09,.02),(.129,.09,.02),(.086,.101,.04),(-.024,.049,.04),(-.14,.024,.01)])
    put(extrude('saddle',path,.049,saddle,.012),(.309,0,.925),(0,-3,0),parent=g)
    for i in range(4):disk('rivet',brass,.34+i*.021,-.069-i*.008,.947,.006,.019,g)
    for t in [-1,1]:
        rod((.315,t*.081,.765),(.742,t*.081,.765),.009,black)
        rod((.54,t*.06,.345),(.704,t*.081,.765),.008,black)
        for i in range(5):rod((.36+i*.09,-.08,.761),(.36+i*.09,.08,.761),.007,black)
    disk('headlamp',chrome,-.514,0,.786,.059,.119,g,(0,-90,0),.034)
    disk('lens',ivory,-.572,0,.786,.048,.026,g,(0,-90,0),.009)
    rod((-.49,0,.744),(-.415,0,.65),.012,chrome)
    # The repair pouch is strapped to the carrier. A rear lens picks up the lamp glow.
    box('tool roll',saddle,.56,0,.84,.302,.194,.141,.039,p=g)
    box('flap',saddle,.56,-.093,.866,.289,.026,.086,.013,p=g)
    for dx in [-.094,.094]:
        for y in [-.105,.099]:
            box('strap',ebony,.56+dx,y,.84,.026,.017,.162,.004,p=g)
        box('strap',ebony,.56+dx,0,.913,.026,.209,.012,.003,p=g)
        frame('buckle',brass,.56+dx,-.124,.849,.041,.037,.006,.007,g)
    red=mat.plain('cat eye',(.611,.016,.005),.167)
    disk('rear lens',red,.829,0,.601,.035,.039,g,(0,51,0),.013)
    rod((.783,0,.618),(.84,0,.578),.017,black)
    # Mudguard accent, brass bell, sit-up grips and aged nickel brakes.
    for x,low,high in [(-.54,17,190),(.54,-7,161)]:
        circle('pinstripe',brass,x,-.023,.345,.366,.004,g,low,high)
        bx,bz=(-.422,.634) if x<0 else (.398,.594)
        for sign in (-1,1):
            rod((bx,sign*.022,bz),(bx+.012,sign*.048,bz+.036),.008,chrome)
            box('brake pad',black,bx,sign*.017,bz,.035,.019,.022,.004,p=g)
        disk('brake pivot',chrome,bx+.012,-.044,bz+.031,.016,.037,g)
    disk('bell',brass,-.324,-.146,1.039,.036,.05,g,(0,0,0),.024)
    rod((-.324,-.146,1),(-.324,-.146,1.034),.014,chrome)
    rod((-.282,0,.836),(.083,0,.834),.004,brass)
    for t in [-1,1]:
        disk('grip end',brass,-.194,t*.249,1.015,.021,.014,g,(0,82,0))
        rod((-.379,.052*t,.846),(-.311,.028*t,.856),.009,chrome)

def lettering():
    # Engraved Roman capitals drawn on a 10 by 15 grid, double strokes on the stems.
    chars={'H':'00 0f,05 95,90 9f,f00,f90,f0f,f9f','O':'31 02 04 0b 1d 3f 6f 8d 9b 94 82 60 30 12 04,3f 1c 13 30,6f 8c 83 60',
        'R':'00 0f,0f 6f 8e 9c 9a 88 67 07,6f 8c 8a 67,47 90,57 90,f00,f90,f0f',
        'L':'00 0f,00 90 93,f0f,f00','G':'9f 9b,9c 7e 5f 3f 1e 0b 04 12 30 60 91 96,66 b6,3f 1b 14 30,76 71 80',
        'E':'00 0f,0f 9f 9c,00 90 93,07 77,75 79,f0f,f00','I':'50 5f,f50,f5f'}
    for ix,ch in enumerate('HORLOGERIE'):
        x=-.38+(ix-4.5)*.295-.061
        def point(q):
            return np.array((x+.0134*int(q[0],16),-.207,3.449+.0134*int(q[1],16)))
        if ch=='O':
            curve('gilding',brass,[(x+.061+.061*cos(a),-.207,3.549+.099*sin(a)) for a in np.linspace(0,2*pi,49)],[.006+.004*abs(cos(a)) for a in np.linspace(0,2*pi,49)],seg=10)
            continue
        for stroke in chars[ch].split(','):
            if stroke[0]=='f':
                c=point(stroke[1:])
                path=[c+(.029,0,0),c-(.029,0,0)]
            else: path=[point(q) for q in stroke.split(' ')]
            curve('gilding',brass,path,.009 if stroke in ('00 0f','90 9f','50 5f') else .0055,seg=8)
    for s in (-1,1):
        x=-.38+s*1.75
        disk('sign stud',brass,x,-.204,3.547,.028,.034)
        for r in [.059,.077]:circle('sign ornament',brass,x,-.21,3.549,r,.0048)
def masonry(name,material,rows,axis,at,seed,road=False):
    """Setts and bricks with worn rims, variable crown and individual bedding."""
    rng=np.random.default_rng(seed)
    V,F,K=[],[],[]
    N=20
    custom=[]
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
            if not road:
                # An inset of constant width around the rounded rectangle avoids
                # the folded triangles at the narrow ends of long bricks.
                theta=np.tile(np.linspace(0,pi/2,5),4)
                corner=np.repeat(np.arange(4)*pi/2,5)
                unit=np.c_[np.cos(theta+corner),np.sin(theta+corner)]
                signs=np.sign(np.c_[np.cos(corner+.7),np.sin(corner+.7)])
                rad=max(.004,.010-inset)
                w=(signs*([a,b]-np.array([rad,rad]))+unit*rad)/[a,b]
                # Explicit crown normals keep fan triangulation out of grazing light.
                blend=(1.,.94,.52,.092,.012)[t]
                normal=np.c_[unit*blend-slope,np.full(N,math.sqrt(1-blend**2))]
                custom.extend(normal)
            xx,yy=(w*[a,b]+rough*(.0045 if road else .00095)+rng.normal(0,.0007 if road else .00015,(N,2))).T
            zz=level+slope[0]*xx+slope[1]*yy+z+rng.normal(0,.00145 if road else .00032,N)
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
        if not road: custom.append((-slope[0],-slope[1],1.))
        for i in range(N): F.append((big-N+i,big-N+(i+1)%N,big))
    o=mesh(name,V,F,material,True,{'unit':K})
    if not road:
        nn=np.array(custom)
        nn/=np.linalg.norm(nn,axis=1,keepdims=True)
        assert len(nn)==len(o.data.vertices)
        o.data.normals_split_custom_set_from_vertices(nn.tolist())
    return put(o,at,axis)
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
    ux,uy=np.meshgrid(np.linspace(-3.92,4.7,138),np.linspace(-6.5,-.8,98))
    xy=np.c_[ux.ravel(),uy.ravel(),np.zeros(ux.size)]
    x,y,_=xy.T
    deep=hollow(-.23,-3.67,1.88,1.02)+.81*hollow(2,-1.78,1.09,.62)+.60*hollow(-2.3,-1.3,.74,.83)
    xy[:,2]=-.004-.042*deep+.015*fbm(xy,1.4,4)
    mesh('grout',xy,gridf(138,98),grout)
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
        for xx,w,m in [(R-.016,.033,brass),(R-.043,.035,wood),(1.117,.029,wood)]:
            box('mullion',m,X+s*xx,-.058,1.31,w,.08,1.265)
    for t in np.linspace(pi/8,pi*7/8,7):
        curve('fan',wood,[(X+rr*cos(t),-.032,Z+rr*sin(t)) for rr in (.23,1.25)],.014)
    box('springer',wood,X,-.081,Z,R*2,.107,.071)
    box('gold leaf',brass,X,-.14,Z,R*2,.012,.009)
    for x in (D-.25,D+.25):
        frame('door panel',wood,x,.006,.386,.35,.31,.027,.047)
    frame('reveal',wood,D,.05,1.56,.93,1.96,.052,.125)
    box('kick',brass,D,-.021,.228,1.055,.013,.076)
    for z in [1.122,1.96,2.335,2.988]:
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
def interior():
    # Soft white plaster, wood shelves, repair drawers and secondhand timepieces.
    papers=mat.plain('paper',(.639,.405,.173),.72)
    leather=mat.plain('oxblood',(.224,.032,.009),.42)
    linen=mat.plain('beige',(.421,.302,.174),.82)
    books=[wood,walnut,leather,ebony,papers,linen]
    rng=np.random.default_rng(83456)
    for k in range(5):
        cx=-2.44+.825*k+.407
        for j in range(5):
            z=.365+j*.46
            if j==0 or (j==1 and k in (1,2,4)):
                for h in range(3):
                    for t in [-1,1]:
                        x=cx+t*.192
                        box('drawer',walnut,x,2.69,z+h*.134+.071,.372,.244,.128,.003)
                        frame('inset',ebony,x,2.563,z+h*.134+.071,.324,.093,.009,.017)
                        disk('knob',brass,x,2.534,z+h*.134+.071,.021,.049)
            elif (k*3+j)%5 in (1,2):
                x=cx-.35
                while x<cx+.302:
                    w=rng.uniform(.039,.092)
                    h=rng.uniform(.2,.385)
                    y=rng.uniform(2.706,2.838)
                    book=books[rng.integers(0,len(books))]
                    box('spine',book,x+w/2,y,z+h/2,w,.232,h,.008)
                    for r in (h-.04,h-.056,.041):
                        box('ribbed binding',brass,x+w/2,y-.116,z+r,w*.91,.006,.007,.001)
                    x+=w+.003
            else:
                for s in [-1,1]:
                    x=cx+.183*s
                    r=rng.uniform(.097,.158)
                    m=books[rng.integers(0,4)]
                    box('plinth',m,x,2.733,z+.026,r*2+.034,.171,.052)
                    if (j+s+k)%3==0:box('housing',m,x,2.738,z+r+.037,r*2+.012,.136,r*2+.019)
                    disk('wall movement',m,x,2.718,z+r+.044,r,.137)
                    disk('paper dial',papers,x,2.635,z+r+.044,r*.768,.042)
                    circle('gilt ring',brass,x,2.617,z+r+.044,r*.848,.01)
                    disk('hub',black,x,2.604,z+r+.044,.011,.023)
                    for l in [.62,.43]:
                        a=rng.uniform(-2.75,2.75)
                        curve('hand',black,[(x,2.605,z+r+.044),(x+r*l*sin(a),2.604,z+r+.044+r*l*cos(a))],.004)
                    for k2 in range(12):
                        a=k2*pi/6
                        box('chapter mark',black,x+r*.649*sin(a),2.611,z+r+.044+r*.649*cos(a),.004,.005,.016,.001,(0,k2*30,0))
    # A high worktop separates the display from the repair shop.
    box('desk',walnut,-.55,1.718,.409,3.681,.61,.549)
    box('bench top',walnut,-.55,1.694,.717,3.725,.697,.065)
    for i in range(9):
        x=.31+i*.043
        box('ledger',books[i%6],x,1.51,.841,.04,.199,.199,.006)
    for i in range(2):
        x=[-.61,.89][i]
        disk('lamp base',brass,x,1.62,.787,.13,.075,rot=(0,0,0))
        disk('lamp column',brass,x,1.62,1.02,.022,.441,rot=(0,0,0))
        put(lathe('glass shade',[(.132,-.032),(.13,.075,.016),(.083,.173,.017),(.013,.18)],globe,48),(x,1.62,1.22))
        rig.area((x,1.62,1.157),(x,1.64,.77),(.16,.16),7,(1,.361,.082))
    for i in range(1):
        x=-2.352+i*.028
        disk('regulator',walnut,x,1.167,1.956,.412,.174,rot=(0,90,0))
        disk('regulator dial',ivory,x+.102,1.167,1.956,.361,.032,rot=(0,90,0))
    reg=group('regulator face',(-2.298,1.167,1.956),(0,0,90),scale=.863)
    dial(reg,False,3)
    # Glass door with a small suspended enamel plaque.
    for t in [-1,1]:
        curve('chain',brass,[(D,.05,1.911),(D+t*.216,.047,1.549)],.0037)
    box('hours',wood,D,.038,1.449,.556,.028,.202,.008,(0,3,0))
    a=group('hours sign',(D,.012,1.449),(0,3,0))
    frame('gilded rule',brass,0,.006,0,.517,.169,.008,.009,a)
    glyphs('OUVERT',ivory,(0,0,0),.102,a,spacing=1.21)
    # Brass shelf labels down low, outside the silhouettes of the clocks.
    for x in (-1.82,-1.05,-.27):
        box('card',papers,x,.115,.788,.131,.014,.061,.004,(-14,0,0))
        for h in [-.013,.006,.016]:
            box('printing',ebony,x,.106,.787+h,.073 if h==.006 else .046,.002,.004,.0006)

def planting():
    """Curled leaf meshes at different stages of maturity, on footway and on vines."""
    rng=np.random.default_rng(3912)
    m,t,o=mat.new('Virginia creeper')
    p=t.pos()
    col=t.mix(t.rng(t.attr('season'),.05,.86),(.009,.029,.009),(.139,.192,.023))
    col=t.mix(t.rng(t.attr('season'),.814,1),col,(.369,.067,.011))
    col=t.tone(col,.93,p,72)
    shader=mat.fin(t,o,col,t.rng(t.noise(p,42),.25,.73,.139,.44),t.bump(t.noise(p,89),.4,.0015))
    mat.add_translucent(t,o,shader,col,.23)
    V,F,K=[],[],[]
    def leaf(center,axis,normal,length,width,value,ground=False):
        a=np.array(axis,dtype=float)
        a/=np.linalg.norm(a)
        b=np.cross(a,normal)
        b/=np.linalg.norm(b)
        c=np.cross(b,a)
        start=len(V)
        bend=rng.uniform(-.42,.39)
        fold=rng.uniform(.125,.54)
        curl=rng.uniform(-.42,.46)
        for i in range(9):
            u=i/8
            v=(.029+.97*sin(pi*u**.787)**.814)*(.89+.11*cos(i*pi))
            for j in [-1,-.068,0,.068,1]:
                h=abs(j)*fold*v*width+length*(bend*u*(1-u)+curl*u*j*.315)
                if ground:h*=.32
                V.append(center+length*a*u+b*width*j*v+c*(h+(.0008 if j==0 else 0)))
                K.append(value)
        F.extend(gridf(5,9,start))
    for x0,y0,z0,runs,span,depth,angle in [(-3.278,-2.906,4.604,21,1.78,2.24,1),(-3.302,-.54,4.16,13,1.06,1.356,1),(3.732,-.386,4.607,43,2.41,2.847,0),(4.156,-1.01,4.206,16,1.32,2.114,1)]:
        for h in range(runs):
            length=rng.uniform(.42,1.06)*depth
            seed=rng.uniform(-.5,.5)*span
            if angle==0:length*=min(1,1.13+seed*.423)
            phase=rng.random()*6
            vertices=[]
            for i in range(34):
                u=i/33
                slide=seed+.071*sin(phase+u*7)+.091*sin(u*9+seed*4)
                off=.078*sin(u*5+phase)
                x=x0+(off if angle else slide)
                y=y0+(slide if angle else off)
                z=z0-u*length
                vertices.append((x,y,z))
                for t in range(2):
                    theta=rng.uniform(-pi,pi)
                    axis=(cos(theta),-abs(sin(theta)),rng.uniform(-1.1,.36)) if not angle else ((1 if x<0 else -1)*abs(sin(theta)),cos(theta),rng.uniform(-1.21,.28))
                    normal=(rng.uniform(-.55,.55),-1,rng.uniform(.16,1.55)) if not angle else ((1 if x<0 else -1),rng.uniform(-1,1),rng.uniform(.13,.88))
                    l=rng.uniform(.062,.155)*(1-u**5*.39)
                    leaf(np.array([x,y,z]),axis,normal,l,l*rng.uniform(.28,.47),rng.random()*.892)
            curve('creeper',walnut,vertices,np.linspace(.008,.001,34),seg=6)
    # Moss, low clumps at joints and a spill of ivy in a terracotta planter.
    clay=mat.plain('terracotta',(.272,.076,.028),.61)
    for x,y,r,h in [(-2.916,-.398,.221,.469),(-2.598,-.53,.147,.281),(3.96,-.525,.139,.265)]:
        shape=[(.001,.0),(.72*r,.0,.018),(.965*r,.79*h), (1.079*r,.814*h,.017),(1.078*r,h,.024),(.882*r,h,.007),(.779*r,.51*h),(.001,.51*h)]
        put(lathe('pot',shape,clay,72),(x,y,.11))
        disk('soil',grout,x,y,h+.073,r*.896,.02,rot=(0,0,0))
        for i in range(112):
            a=i*2.39
            u=rng.uniform(.18,.93)
            base=np.array([x+u*.72*r*cos(a),y+u*.72*r*sin(a),h+.074])
            axis=(cos(a),sin(a),1.192-1.34*u+rng.uniform(-.88,.86))
            leaf(base,axis,(rng.uniform(-.51,.56),-.26,1),r*rng.uniform(.39,1.51),r*rng.uniform(.094,.26),rng.uniform(0,.83))
        if x<-2.73:
            for j in range(15):
                top=np.array([x+rng.uniform(-.237,.221),y+rng.uniform(-.223,.215),h+.126+rng.uniform(.111,.456)])
                curve('stem',wood,[base,(base+top)*.5+[.014,0,.038],top],.004,seg=6)
                for i in range(19):
                    u=rng.random()
                    a=i*2.39
                    leaf((1-u)*base+u*top,(cos(a),sin(a),rng.uniform(-.6,.43)),(-.3,-.2,1),rng.uniform(.058,.127),.036,rng.uniform(.08,.77))
    for x,y,z,count in [(-3.06,-.773,.111,19),(1.528,-.471,.112,11),(3.568,-.445,.112,19),(-2.39,-1.06,.028,18),(2.04,-3.563,.017,9),(-1.762,-3.922,.013,9)]:
        for i in range(count):
            a=rng.random()*pi*2
            p=np.array([x+rng.uniform(-.43,.422),y+rng.uniform(-.133,.109),z])
            if z>.1:p[1]=max(p[1],-.736)
            leaf(p,(cos(a),sin(a),.034),(0,0,1),rng.uniform(.07,.121),.035,rng.uniform(.771,1.0),True)
    mesh('leaves',V,F,m,True,{'season':K})

def alleys():
    # Adjacent iron grille on the shaded return wall.
    lower=group('return',(-3.403,-2.52,.08),(0,0,90))
    box('lintel',stone,0,0,2.918,1.88,.276,.21,.016,p=lower)
    box('jamb',ebony,0,0,1.396,1.714,.142,2.78,p=lower)
    frame('iron rim',black,0,-.093,1.391,1.701,2.75,.068,.105,lower)
    for j in range(12):
        x=-.722+.13*j
        box('shutters',enamel,x,-.077,1.46,.124,.052,2.41,.007,p=lower)
        curve('bar',black,[(x,-.183,.14),(x,-.183,2.77)],.017,lower)
        for h in [.374,1.26,2.43]:
            disk('rivet',brass,x,-.219,h,.025,.03,lower)
    for z in [.374,1.26,2.43]:box('tie',black,0,-.162,z,1.708,.069,.063,p=lower)
    box('sill',stone,0,-.086,.013,1.924,.46,.271,.012,p=lower)
    blue=mat.plain('Paris blue',(.012,.038,.095),.287)
    box('enamel',blue,1.917,-.056,1.85,.225,.028,.146,.006)
    frame('line',ivory,1.917,-.072,1.85,.208,.131,.004,.006)
    glyphs('18',ivory,(1.917,-.078,1.85),.136)
    # Lantern backplate and a curved brace.
    curve('swan neck',black,[(2.296,-.095-.35*cos(a),2.257+.39*sin(a)) for a in np.linspace(pi/2,.024,22)],.017)
    for i in range(2):
        curve('wire',black,[(-3.5,-.21,4.187+i*.123),(-1.6,-.254,3.983+i*.08),(1.6,-.303,3.897+i*.103),(4.372,-.313,4.221+i*.059)],.0054)


def details():
    # Warm points on the worktop show up again in the low puddle.
    lamp=glow('reading light',(1,.378,.079),6.8)
    for x in [-1.746,-.797]:
        y=1.024
        z=1.223 if x<-1.3 else 1.187
        disk('base',brass,x,y,.789,.094,.071,rot=(0,0,0))
        disk('support',brass,x,y,(z+.761)/2,.017,z-.761,rot=(0,0,0))
        put(lathe('library light',[(.003,-.07),(.036,-.065),(.058,-.041,.02),(.066,.031,.016),(.047,.059),(.031,.064),(.011,.076)],lamp,36),(x,y,z))
        put(lathe('cap',[(.073,.039),(.066,.054),(.052,.064),(.031,.071),(.014,.086)],brass,36),(x,y,z))
    # Repair bench extends under the small lamps.
    box('counter',walnut,-1.01,1.325,.702,2.43,.89,.111)
    # A lead flashing and carved keystone support the arch.
    for s in [-1,1]:
        x=X+s*1.131
        disk('carving',brass,x,-.088,3.011,.062,.048)
        circle('roundel',wood,x,-.121,3.011,.112,.018)
        for k in range(6):
            a=k*pi/3
            disk('petal',brass,x+.085*sin(a),-.088,3.011+.085*cos(a),.017,.035)
    # Water beads cling mainly to the vertical edges and lintel.
    rng=np.random.default_rng(8034)
    vv,ff=[],[]
    for i in range(1756):
        x=rng.uniform(-1.229,1.229)
        z=rng.uniform(.75,1.876)
        if abs(x)<.85 and z<1.73 and rng.random()<.81:continue
        w=rng.uniform(.00061,.0039)
        if i%44==0:w*=1.65
        rr=np.array([.03,.85,1,.55,.01])[:,None]
        h=np.array([-.41,-.19,0,.15,.199])[:,None]
        a=np.arange(8)*pi/4
        ux=X+x+w*rr*np.cos(a)
        uz=z+w*rng.uniform(1.01,1.86)*rr*np.sin(a)
        uy=.0155+h*w+0*ux
        ff.extend(gridf(8,5,len(vv),True))
        vv.extend(np.stack((ux,uy,uz),2).reshape(-1,3))
    mesh('_drops window',vv,ff,glass)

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
    lettering()
    timepiece()
    display()
    bicycle()
    road()
    lighting()
    interior()
    alleys()
    planting()
    details()
    for l in bpy.data.objects:
        if l.type=='LIGHT':
            l.visible_transmission=False
            if l.location.y>0: l.visible_glossy=False
