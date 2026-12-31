"""Morning service, hand-thrown red clay and pressed linen. Profiles and hanging folds in mm."""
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
    "hero": dict(loc=(0,-.725,.361),target=(0,0,.058),lens=72,fstop=12.5,focus=(0,-.047,.075)),
    "macro": dict(loc=(.112,-.338,.176),target=(.095,-.077,.039),lens=68,fstop=16.,focus=(.095,-.071,.05)),
}
DEVELOP = dict(ev=.26, grain=.014, bloom=.16,vig=.22)
REVIEW_REGIONS = {"hero":{
    "Loop and left seam": (0,.11,.38,.69),
    "Lid and spout": (.26,0,.89,.52),
    "Throwing, foot and grain": (0,.39,.67,1),
    "Cup, tea, linen and table": (.51,.43,1,1),
}}
P = (-.031,.029,0)
A = (0,0,-22)
C = (.098,-.085,.006)
N = (.117,-.087,0)
R = (0,0,-13)

from scipy.interpolate import CubicSpline, PchipInterpolator
from kit.geo import mesh, gridf, coords, set_coords, ss
from numpy import pi,sin,cos,exp,hypot,sqrt
import bpy

def fair(points,step=.32):
    p=np.array(points,float)
    d=np.cumsum([0,*np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1)])
    t=np.concatenate([np.linspace(a,b,max(3,int((b-a)/step)),endpoint=False) for a,b in zip(d,d[1:])]+[[d[-1]]])
    return CubicSpline(d,p,bc_type='natural')(t)

# Radial ordinates in the handle's section plane
outline = [(47,6),(52,7),(61,11),(71,18),(80,30),(84.4,42),(85.5,52),
           (84,65),(79,78),(70,89),(59,97.7),(51,102),(48.9,103.6)]
wall=PchipInterpolator(np.array(outline)[:,1],np.array(outline)[:,0])
def thrown(name,path,m,seg=312,amount=1):
    profile=fair(path,.36)
    ob=lathe(name,profile*.001,m,seg)
    v=coords(ob)*1000
    x,y,z=v.T
    r=hypot(x,y)
    a=np.arctan2(y,x)
    # very shallow throwing marks and slight eccentricity of the fired rim
    u=z+.18*sin(a+.11*z)+.07*sin(3*a)
    mark=.095*sin(u*1.08+.37*cos(.53*u))+.055*sin(u*1.77)+.036*sin(u*2.79)
    delta=.148*sin(2*a+.04*z)+.075*cos(3*a+.064*z)+.52*mark*ss(5,18,z)
    v[:,:2]*=(1+amount*ss(12,28,r)*delta/np.maximum(1,r))[:,None]
    v[:,2]+=amount*ss(0,12,z)*ss(5,22,r)*(.17*sin(2*a+.4)+.075*cos(3*a+1.6))
    set_coords(ob,v*.001)
    return ob

def vessels(m,lining):
    pot=thrown("pot",[(.01,3.7),(39,3.5),(43,3.3),(44,2.5),(44.5,.65),(45,.12),(46,0),(48,0),
            (49,.23),(49.45,.9),(49.5,3.5),(49.1,4.4),(47.2,4.95),(46.7,5.5),*outline,
            (48.35,104.7),(48.5,105.35),(49.25,106.08),(49.4,107),(49.14,107.68),(48.44,108.1),
            (46.5,108.25),(43.7,108.15),(43.4,107.6),(43.3,104),(41,103.6),(40,103),(41,101.8),
            (54,95),(66,86),(74,75),(79,63),(80,51),(76,33),(65,19),(45,10),(.01,9)],m)
    put(pot,P,A)
    lid=thrown("lid",[(1.6,118),(15,117.2),(30,113.8),(37,109),(38,105.6),(38.8,101.2),(39.5,100.65),
        (41.6,100.8),(42.1,101.4),(42.22,107.8),(42.85,108.38),(46,108.48),(47.5,108.9),(48.1,109.7),
        (48.22,110.58),(47.96,111.45),(46.55,112.16),(45,112.56),(43.87,113),(43.1,113.2),(42.6,113.08),
        (42.2,113.12),(41.9,113.63),(41,114.32),(35,117.2),(23,121.6),(13,123.74),(10,124.26),
        (8.6,124.86),(8.23,125.5),(8.6,126),(9,126.6),(8.64,127.45),(7.25,129.6),(7.3,131.6),
        (8.6,133.2),(12.55,135.6),(14.3,137.8),(14.67,140.4),(13.56,142.86),(10,144.65),(5.9,145.2),
        (3.5,144.98),(2,144.7),(1.42,144.1),(1.36,143),(1.46,134),(1.5,120),(1.6,118)],m)
    lid.data.materials[0]=clay()
    put(lid,P,A)
    cup=thrown("cup",[(.01,2.6),(17,2.6),(18.7,1.7),(19,.5),(19.4,.06),(20.8,0),(22.4,0),(23,.4),
        (23.15,1.15),(23.1,2.4),(22.7,3.6),(23,4.1),(25,5.1),(29.65,8.7),(34,14.6),(37,22.6),
        (39,32.6),(40.15,43.4),(40.77,49.46),(41.03,50.55),(40.85,51.55),(40.32,52.06),(39.56,52.3),
        (38.83,52.21),(38.17,51.93),(37.82,51.4),(37.39,48.8),(36.91,43.3),(36.13,35),
        (34.3,24.9),(30.3,15.6),(24,9.7),(15,7.8),(.01,7.2)],m,256,.55)
    cup.data.materials[0]=clay([(.044,.00041),(.0462,.0002)])
    cup.data.materials.append(lining)
    for f in cup.data.polygons:
        if f.center.z>.052 or (f.normal.x*f.center.x+f.normal.y*f.center.y < 0 and f.center.z>.006) or (f.center.z>.006 and f.normal.z>.9):
            f.material_index=1
    put(cup,C)

def pull(name,path,m,scale,hollow=False):
    # Plane sweep with a broad elliptical section and shoulder-conforming fillets
    p=fair(path,.48)
    x,z,r=p.T
    dx,dz=np.gradient(x),np.gradient(z)
    speed=hypot(dx,dz)
    T=np.stack([dx/speed,x*0,dz/speed],1)
    V=np.stack([-dz/speed,x*0,dx/speed],1)
    centre=np.stack([x,x*0,z],1)
    seg=80
    a=np.linspace(0,2*pi,seg,endpoint=False)[None,:,None]
    basis=cos(a)*np.array([0.,scale,0])+sin(a)*V[:,None,:]
    Q=centre[:,None,:]+r[:,None,None]*basis
    def gap(v):
        return hypot(v[...,0],v[...,1])-wall(np.clip(v[...,2],6,103.6))
    def socket(q,k):
        # Find the last section still under the clay skin along each meridian
        g=gap(q)
        rows=[]
        for j in range(seg):
            i=np.flatnonzero(g[:,j] > 0)[0]
            part=q[i-1:,j,:]
            f=-g[i-1,j]/(g[i,j]-g[i-1,j])
            start=part[0]*(1-f)+part[1]*f
            rows.append(np.vstack([start,part[1:]]))
        end=[]
        n=36
        for j,row in enumerate(rows):
            # Begin the join just inside the vessel and flare into it
            d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(row,axis=0),axis=1))]
            v=row[:n]
            u=ss(8.,0.,d[:n])
            radial=v[:,:2]/hypot(v[:,0],v[:,1])[:,None]
            side=basis[k,j]
            v+=u[:,None]*side*3.8
            v[:,:2]+=radial*((d[:n]*.78-.9-gap(v))*u)[:,None]
            end.append(row)
        return end
    left=socket(Q.copy(),0)
    if not hollow:
        right=socket(Q[::-1].copy(),-1)
    parts=[]
    bore_start=[]
    for j,part in enumerate(left):
        mid=len(Q)//2
        v=part[:len(part)-len(Q)+mid]
        if not hollow:
            v=np.vstack([v,right[j][:len(right[j])-mid][::-1]])
        else:
            # lip rolls from the exterior back into the bore
            v=part
            b=basis[-1,j]
            for a1 in np.linspace(.01,pi,13):
                v=np.vstack([v,centre[-1]+(r[-1]-1.55+1.55*cos(a1))*b+1.55*sin(a1)*T[-1]])
            v=np.vstack([v,(centre+(r-3.1)[:,None]*basis[:,j])[::-1][1:]])
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))]
        if hollow:
            bore_start.append((d[len(part)+12]+.6)*479/d[-1])
        parts.append(CubicSpline(d,v)(np.linspace(0,d[-1],480)))
    obj=mesh(name,np.stack(parts,1)*.001,gridf(seg,480,wrap=True),m)
    if hollow:
        bore=mat.plain("Dark interior of spout",(.149,.032,.013),.61)
        obj.data.materials.append(bore)
        for f in obj.data.polygons:
            if (f.index//seg)>bore_start[f.index%seg]:
                f.material_index=1
    put(obj,P,A)

def handles(m):
    pull("handle",[(-56,32,11.2),(-78,28.5,9.8),(-92,28,8.15),(-110,34,7.65),
        (-125,52,7.45),(-130.5,74,7.7),(-127,92,7.95),(-117,103.6,8.1),(-102,109,8.3),
        (-84,109.1,8.3),(-65,101.3,8.9),(-45,90,10.7)],m,1.18)
    pull("spout",[(54,56,24),(76,59.9,22.5),(93,67.4,18.3),(105,80.1,14.75),
          (115,98,12.3),(123,110.5,10.95),(134.5,121.9,10.4),(145,126.3,11.7),
          (148,127.3,12.5)],m,1,True)

def napkin(m):
    # Four continuous passes of a folded napkin with offset selvages.
    # x runs along each pressed length. Distance from the cup restricts lift.
    nx,ny=258,176
    X=[];H=[];L=[]
    for k,(x0,x1) in enumerate([(-108,109),(109,-106),(-106,105),(105,-102)]):
        X.extend(np.linspace(x0,x1,nx))
        H.extend([k]*nx)
        L.extend([k]*nx)
        if k<3:
            a=np.linspace(0,pi,12)[1:-1]
            X.extend(x1+(-1)**k*1.6*sin(a))
            H.extend(k+.5-.5*cos(a))
            L.extend(k+a/pi)
    x,y=np.meshgrid(X,np.linspace(-66.5,66.5,ny))
    l=np.array(L)[None,:]
    h=np.array(H)[None,:]
    x=x+1.55*sin(y*.074+.14*l)+1.22*cos(.023*y)-y*.013*l+.13*sin(.5*y)
    y=y+3.35*(l-1.9)+.022*x*l + .81*cos(x*.1+.4*l) + .43*sin(x*.24-l*.54)
    # Approximately 1.1 mm cloth, compressed under the foot
    dist=hypot(x+19.0,y+2.34)
    fade=ss(25,52,dist)
    lift= .68+.58*sin(.078*x+.024*y+.27*l)*cos(.138*y-.9)
    lift+=2.6*exp(-((y+35+.36*x-5*sin(.08*x)) / 6.5)**2) * ss(0,-52,x)
    lift+=1.6*exp(-((x+72+.25*y+6*sin(.045*y))/7.2)**2)
    lift+=2.7*exp(-((x-44-.5*y+6*cos(.091*y))/9.6)**2)
    lift+=1.5*exp(-((x+.25*y-8*sin(.051*x-1.2))/5.)**2)*ss(-26,-65,y)
    lift+=.85*(1+sin(.12*x+.65*l))*ss(-48,-66,y)
    lift+=.48*(1+sin(.37*x-.2*l))*ss(-59,-66,y)
    lift+=.75*exp(-((y+61.7-.8*sin(.12*x)-2*(l-3)) / 1.8)**2)
    lift+=4.85*exp(-((x+80-.38*y-4*cos(.064*y))/9.1)**2)*ss(-12,-68,y)
    lift+=3.65*exp(-((x+34+.44*y-6*cos(.081*y))/8.5)**2)*ss(-27,-61,y)
    lift+=5.2*exp(-((x-58-.35*y)/8.5)**2)*ss(39,-44,y)
    lift+=1.03*(1+sin(.199*x-.3*l))*ss(-44,-66,y)
    z=.57+h*1.62+fade*(h/3)**1.3*lift
    u=np.linspace(-66.5,66.5,ny)[:,None]
    z+=fade*(h/3)*ss(56,66,abs(u))*(.48+.3*sin(.2*x+.5*l))
    z-=fade*(h/3)*.45*exp(-((u+59.7)/.9)**2)
    q=np.stack([x,y,z],2)
    selvedge=np.broadcast_to(np.array(X)+102.+240.*(l<2.9),x.shape)
    ob=mesh("napkin",q*.001,gridf(x.shape[1],ny),m,attrs={"selvage":selvedge.ravel()})
    # Running stitches pick up the pressed front hem
    stitch=mat.plain("Flax stitching",(.28,.4,.55),.78)
    for curve in (q[9,-nx:,:],q[:,-8,:]):
        course=np.arange(len(curve))
        t=np.linspace(course[0],course[-1],len(curve)*9)
        path=CubicSpline(course,curve)(t)
        path[:,2]+=.53+.247*cos(t*2*pi/3.3)
        put(tube("stitches",path*.001,.000168,stitch,8),N,R)
    s=ob.modifiers.new('Weave thickness','SOLIDIFY')
    s.thickness=.00114
    s.offset=0
    s=ob.modifiers.new('Soft selvedge','BEVEL')
    s.width=.00051
    s.segments=3
    put(ob,N,R)

def clay(bands=()):
    m,t,o=mat.new('Fired terracotta')
    co=t.obj()
    z=t.xyz(co)[2]
    raw=t.noise(co,42,5,.51,.16)
    body=t.mix(t.rng(raw,.25,.74),(.309,.063,.028),(.553,.157,.062))
    body=t.tone(body,.45,co,220,.65,1.3)
    grain=t.noise(co,835,1.7,.58)
    dark=t.rng(grain,.669,.732,0,.89)
    pale=t.rng(grain,.312,.26,0,.72)
    body=t.mix(dark,body,(.055,.014,.005))
    body=t.mix(pale,body,(.87,.55,.31))
    # Two fine slip trails in the clay on vessel shoulders
    ht=t.m("ADD",z,t.rng(t.noise(co,100,3),.3,.7,-.00023,.00023))
    for y,width in bands:
        f=t.rng(t.m('ABSOLUTE',t.m('SUBTRACT',ht,y)),width,width+.00015,1,0)
        body=t.mix(f,body,(.79,.46,.255))
    n=t.bump(t.noise(co,188,4),.18,.0003)
    n=t.bump(grain,.41,.00019,n)
    n=t.bump(dark,.22,-.00024,n)
    mat.fin(t,o,body,t.rng(raw,.28,.72,.43,.58),n,IOR=1.47)
    return m

def cloth():
    m,t,o=mat.new("Washed indigo")
    co=t.obj()
    x,y,z=t.xyz(co)
    def wave(z,sc):
        return t.m("SINE",t.m("ADD",t.mul(z,sc),t.mul(t.noise(co,200,2),3.4)))
    a,b=wave(x,9380),wave(y,8600)
    w=t.m("ADD",t.mul(a,.24),t.mul(b,.25))
    base=t.mix(t.rng(t.noise(co,69,5),.26,.71),(.027,.083,.177),(.093,.218,.367))
    base=t.mix(t.rng(w,-.42,.47),base,t.mix(.43,base,(.315,.47,.61)))
    edge=t.attr("selvage")
    for pos,width in ((10.3,1.26),(14.2,.49),(16.6,.42)):
        f=t.rng(t.m('ABSOLUTE',t.m('SUBTRACT',edge,pos)),width,width+.29,1,0)
        base=t.mix(f,base,(.53,.617,.641))
    base=t.mix(t.rng(w,-.41,.45),base,(.49,.47,.39),"MULTIPLY")
    base=t.tone(base,.89,co,1040)
    n=t.bump(w,.63,.00019)
    n=t.bump(t.noise(co,740,4),.45,.00027,n)
    mat.fin(t,o,base,t.rng(t.noise(co,32,5),.26,.66,.68,.87),n,
        Sheen_Weight=.21,Sheen_Roughness=.66,Specular_IOR_Level=.23)
    return m

def beverage():
    m=mat.clear('Assam',tint=(1,.97,.89),ior=1.333,smudge=.04,shadow=.94)
    nt=mat.NT(m.node_tree)
    out=next(node for node in nt.n if node.type=='OUTPUT_MATERIAL')
    absorb=nt("VolumeAbsorption",{"Color":(.93,.55,.005,1),"Density":72})
    nt.l.new(absorb.outputs[0],out.inputs['Volume'])
    p=[(.0001,7),(16,7.25),(25,9.35),(31,15.6),(34.9,25),(36.6,35),(37.22,42),(37.37,44.05),
        (37,44.1),(36.8,43.82),(36.46,43.33),(35.9,42.97),(34.9,42.76),(32,42.68),(28,42.68),(4,42.68),(.0001,42.68)]
    put(lathe('_tea',np.array(p)*.001,m,256),C)

def head():
    # Sparse lens-shaped bubbles trapped by the meniscus
    rnd=np.random.default_rng(307)
    m=mat.plain("Foam",(.102,.045,.009),.059,Coat_Weight=.64,Coat_Roughness=.082,Metallic=.24,Transmission_Weight=.22,IOR=1.338)
    vv=[];ff=[]
    for start,count in ((.26,6),(.65,6),(.95,3),(1.28,6),(2.22,5),(2.59,2)):
        th=start
        for i in range(count):
            r=rnd.uniform(.27,.79)
            rho=35.52-rnd.uniform(-.23,.32)
            z=42.98+(rho-35.7)*.22
            a=np.linspace(0,2*pi,14,endpoint=False)
            b=np.linspace(-.4,pi/2-.01,9)[:,None]
            x1,y1=r*cos(a)*cos(b),r*sin(a)*cos(b)
            q=np.stack([(rho+x1)*cos(th)-y1*sin(th),(rho+x1)*sin(th)+y1*cos(th),
                       z+.22*x1+.68*r*sin(b)],2)
            ff.append(gridf(len(a),len(b),wrap=True)+len(vv)*q.shape[0]*q.shape[1])
            vv.append(q);th+=(r+.79)/rho
    put(mesh("_tea bubbles",np.vstack(vv)*.001,np.vstack(ff),m),C)

def stage():
    oak=mat.wood("Oiled pale oak",(.34,.20,.101),(.775,.61,.413),.5,s=.97,ring=36,wear=.17)
    put(rbox("oak",(1.8,1.8,.035),oak),(0,.12,-.0175),(0,0,8))
    rig.room(s=.29)
    rig.area((-.59,.29,.49),(0,0,.06),(.46,.64),10.4,(.91,.94,1))
    rig.area((.55,-.4,.44),(0,0,.06),(.5,.7),2.53,(1,.94,.82))
    for x in (-.077,.066):
        rig.area((x,.43,.293),C,(.126,.32),.228,(.9,.93,1))
    rig.sun(245,32,3.08,4.3,(1,.814,.62))
    mullion=mat.plain("window",(.24,.17,.11))
    for y,w in ((-.16,.465),(.402,.063),(.759,.14)):
        ob=put(rbox("_sash",(.025,w,1.),mullion),(-.426,y,.46))
        ob.visible_camera=False
    # Occluding leaves beyond the window, seen only by their penumbras
    rng=np.random.default_rng(804)
    for yc,spread,num in ((.6,.13,36),(.115,.06,17)):
        for i in range(num):
            y=rng.normal(yc,spread)
            z=rng.normal(.33,.156)
            r=rng.uniform(.021,.065)
            a=np.linspace(0,pi,18)
            v=np.linspace(-1,1,8)[:,None]
            yy=r*cos(a)+0*v
            zz=v*r*.52*sin(a)
            xx=r*cos(a)**2*.36+.26*abs(zz)
            ob=mesh('_leaf',np.stack([xx,yy,zz],2),gridf(18,8),mullion)
            put(ob,(-.445,y,z),(rng.uniform(-60,80),rng.uniform(-16,16),0))
            ob.visible_camera=False

def build():
    stage()
    m=clay()
    inside=mat.plain("Honey slip",(.767,.561,.355),.20,Coat_Weight=.29,Coat_Roughness=.127)
    vessels(clay([(.091,.00041),(.0932,.0002)]),inside)
    handles(m)
    beverage()
    head()
    napkin(cloth())
