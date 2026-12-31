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
    "hero": dict(loc=(0,-.725,.361),target=(0,0,.058),lens=72,fstop=9.,focus=(0,-.045,.069)),
    "macro": dict(loc=(.112,-.338,.176),target=(.088,-.077,.039),lens=68,fstop=11.),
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
C = (.094,-.081,.006)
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
    delta=.148*sin(2*a+.04*z)+.075*cos(3*a+.064*z)+mark*ss(5,18,z)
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
    put(lid,P,A)
    cup=thrown("cup",[(.01,2.6),(17,2.6),(18.7,1.7),(19,.5),(19.4,.06),(20.8,0),(22.4,0),(23,.4),
        (23.15,1.15),(23.1,2.4),(22.7,3.6),(23,4.1),(25,5.1),(29.65,8.7),(34,14.6),(37,22.6),
        (39,32.6),(40.15,43.4),(40.77,49.46),(41.03,50.55),(40.85,51.55),(40.32,52.06),(39.56,52.3),
        (38.83,52.21),(38.17,51.93),(37.82,51.4),(37.39,48.8),(36.91,43.3),(36.13,35),
        (34.3,24.9),(30.3,15.6),(24,9.7),(15,7.8),(.01,7.2)],m,256,.55)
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
        parts.append(CubicSpline(d,v)(np.linspace(0,d[-1],480)))
    obj=mesh(name,np.stack(parts,1)*.001,gridf(seg,480,wrap=True),m)
    put(obj,P,A)

def handles(m):
    pull("handle",[(-56,32,11.2),(-78,28.5,9.8),(-92,28,8.15),(-110,34,7.65),
        (-125,52,7.45),(-130.5,74,7.7),(-127,92,7.95),(-117,103.6,8.1),(-102,109,8.3),
        (-84,109.1,8.3),(-65,101.3,8.9),(-45,90,10.7)],m,1.18)
    pull("spout",[(54,51,25),(76,53.7,23.7),(93,61,19.7),(105,74.3,15.75),
          (115,95,12.5),(123,110.5,10.95),(134.5,121.9,10.4),(145,126.3,11.7),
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
    # Approximately 0.8 mm cloth, compressed under the foot
    dist=hypot(x+23.8,y-.66)
    fade=ss(25,52,dist)
    lift= .68+.58*sin(.078*x+.024*y+.27*l)*cos(.138*y-.9)
    lift+=2.6*exp(-((y+35+.36*x-5*sin(.08*x)) / 6.5)**2) * ss(0,-52,x)
    lift+=1.6*exp(-((x+72+.25*y+6*sin(.045*y))/7.2)**2)
    lift+=2.7*exp(-((x-44-.5*y+6*cos(.091*y))/9.6)**2)
    lift+=1.5*exp(-((x+.25*y-8*sin(.051*x-1.2))/5.)**2)*ss(-26,-65,y)
    lift+=.85*(1+sin(.12*x+.65*l))*ss(-48,-66,y)
    lift+=.48*(1+sin(.37*x-.2*l))*ss(-59,-66,y)
    lift+=.75*exp(-((y+61.7-.8*sin(.12*x)-2*(l-3)) / 1.8)**2)
    z=.39+h*1.74+fade*(h/3)**1.3*lift
    u=np.linspace(-66.5,66.5,ny)[:,None]
    z+=fade*(h/3)*ss(56,66,abs(u))*(.48+.3*sin(.2*x+.5*l))
    z-=fade*(h/3)*.45*exp(-((u+59.7)/.9)**2)
    q=np.stack([x,y,z],2)
    ob=mesh("napkin",q*.001,gridf(x.shape[1],ny),m)
    s=ob.modifiers.new('Weave thickness','SOLIDIFY')
    s.thickness=.00078
    s.offset=0
    s=ob.modifiers.new('Soft selvedge','BEVEL')
    s.width=.00032
    s.segments=3
    put(ob,N,R)

def stage():
    put(rbox("oak",(1.8,1.8,.035),None),(0,.12,-.0175),(0,0,8))
    rig.room(s=.35)
    rig.area((-.59,.29,.49), (0,0,.06),(.46,.64), 12,(1,.915,.81))
    rig.area((.55,-.4,.44), (0,0,.06),(.5,.7), 1.5,(.82,.9,1))

def build():
    stage()
    vessels(None,None)
    handles(None)
    napkin(None)
