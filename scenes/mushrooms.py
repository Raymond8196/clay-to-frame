"""living nature: a cluster of small mushrooms in moss, lit from behind"""
import math, numpy as np, bpy
from mathutils import Matrix, Vector
from kit.geo import *
from kit import mat, rig
CAMS={'hero':dict(loc=(-.045,-.330,.036),target=(.006,.0,.0425),lens=80,fstop=5.6,focus=(.004,-.014,.050)),
      'macro':dict(loc=(-.035,-.170,.040),target=(.006,-.004,.045),lens=85,fstop=6.3,focus=(.004,-.012,.048)),
      'wide':dict(loc=(.05,-.50,.12),target=(0,.02,.035),lens=60,fstop=4.)}
DEVELOP=dict(ev=.0,bloom=.55,thr=.9)
SIZES={'cap_0':(.041,.041,.018)}
LINT_IGNORE=('_','moss','needle','fern','grass','leaf','gills')
BOUNCES=8
MUST_SEE=('cap_0','gills_0','stem_0')
def ground(x,y): p=np.stack([x,y,0*x],1);return .012*np.exp(-((x/.10)**2+((y-.01)/.07)**2))+fbm(p,9,3)*.010+fbm(p,30,3)*.0032-.02*ss(-.02,-.25,y)*0+.03*ss(.10,.60,y)
def cap_mat(name,dark,pale):
    m,t,o=mat.new(name);co=t.obj();r=t.attr('rad');c=t.mix(t.rng(t.m('ADD',r,t.rng(t.noise(co,130,5),.3,.7,-.12,.12)),.05,.95),dark,pale);c=t.tone(c,.55,co,260,.72,1.25);st=t.attr('stri');c=t.mix(t.mul(st,t.rng(r,.35,.9),.55),c,tuple(v*.55 for v in dark));c=t.mix(t.rng(t.noise(co,330,6,.75),.65,.70,0,.7),c,(.10,.045,.018))
    p=mat.fin(t,o,c,t.rng(t.noise(co,170,5),.3,.7,.38,.62),t.bump(t.noise(co,900,5,.65),.22,.00018),**{'Subsurface Weight':.55,'Subsurface Scale':.0035,'Coat Weight':.06,'Coat Roughness':.2});p.inputs['Subsurface Radius'].default_value=(1.,.42,.16);mat.add_translucent(t,o,p,t.mix(.5,c,(.95,.55,.22)),.20);return m
def mushroom(i,base,H,Rc,lean,open_,mats,seed):
    """stem as a swept curve, cap and gills built on its tip"""
    rg=np.random.default_rng(seed);CM,GM,SM=mats;z0=ground(np.array([base[0]]),np.array([base[1]]))[0]-.006;u=np.linspace(0,1,46);b=np.array([*base,z0]);L=np.array([math.cos(lean[0]),math.sin(lean[0]),0])*lean[1]*H;w=rg.normal(0,.03,2)*H
    P=b+np.outer(u,UP)*H+np.outer(u**2.0,L)+np.outer(np.sin(u*math.pi)*1.,[w[0],w[1],0]);rs=Rc*.125*(1.35-.55*ss(0,.35,u)+.12*np.exp(-((u-.04)/.07)**2)+.10*u);tube(f'stem_{i}',P,rs*(1+.05*np.sin(u*30+seed)),SM,28)
    T=P[-1]-P[-3];T/=np.linalg.norm(T);T=T*.8+UP*.2;T/=np.linalg.norm(T);E=bpy.data.objects.new(f'_h{i}',None);link(E);E.location=P[-1];E.rotation_euler=align([T],rg.uniform(0,6))[0]
    na,nr=300,70;a=np.linspace(0,2*math.pi,na,endpoint=False);tmax=math.radians(open_);tt=np.linspace(0,1,nr);ph=tt*tmax;px=np.sin(ph)/math.sin(min(tmax,math.pi/2));pz=(np.cos(ph)-math.cos(tmax))/(1-math.cos(tmax));hc=Rc*(1.15-.0062*open_);umb=.10*np.exp(-(tt/.16)**2)
    lip=np.linspace(0,1,9)[1:];th=Rc*.035;ox,oz=px*Rc,(pz+umb)*hc;nx=np.gradient(oz);nz=-np.gradient(ox);n=np.stack([-nx,-nz],1);n/=np.linalg.norm(n,axis=1,keepdims=True);ix,iz=ox-n[:,0]*th*(1-.4*tt),oz-n[:,1]*th*(1-.4*tt);ix=np.maximum(ix,1e-5)
    p0,p1=np.array([ox[-1],oz[-1]]),np.array([ix[-1],iz[-1]]);tg=np.array([ox[-1]-ox[-2],oz[-1]-oz[-2]]);tg/=np.linalg.norm(tg);w_=np.linspace(0,math.pi,8)[1:-1,None];e1=(p0+p1)/2+(p0-p1)/2*np.cos(w_)+tg*np.linalg.norm(p0-p1)/2*np.sin(w_);prof=np.concatenate([np.stack([ox,oz],1),e1,np.stack([ix,iz],1)[::-1]]);rad=np.r_[tt,np.ones(6),tt[::-1]];NP=len(prof);A=np.tile(a,NP);RR=np.repeat(prof[:,0],na);ZZ=np.repeat(prof[:,1],na);rd=np.repeat(rad,na);ng=int(22+Rc*480);stri=(.5+.5*np.cos(A*ng+.6*np.sin(A*3+seed)))**3;q=np.stack([np.cos(A)*rd,np.sin(A)*rd,0*A+seed],1)
    RR=RR*(1+.035*fbm(q,1.6,2)*rd+.012*np.sin(A*ng)*rd**6);ZZ=ZZ+Rc*(.05*fbm(q+4,1.2,3)*rd-.012*stri*ss(.45,1,rd)+.05*np.sin(A*2+seed)*rd**3);o=mesh(f'cap_{i}',np.stack([RR*np.cos(A),RR*np.sin(A),ZZ],1),gridf(na,NP,wrap=True)[:,::-1],CM,attrs={'rad':rd,'stri':stri});o.parent=E;E.location=Vector(P[-1])-Vector(T)*float(iz[4]);
    V=[];F=[];ga=[]     # gills: full ones and short ones in between
    for k in range(ng*2):
        an=k*math.pi/ng+rg.normal(0,.006);s0=.14 if k%2==0 else rg.uniform(.45,.70);x=np.linspace(s0,.965,14);zt=np.interp(x*Rc,ix,iz);d=(zt-iz[-1])*(.56+.42*x)*ss(s0,s0+(.05 if k%2==0 else .16),x)*(1 if k%2==0 else .92);wv=rg.normal(0,.004)+.010*np.sin(x*9+k);c0=len(V)
        for j in range(14):
            for z in(zt[j]+th*.4,zt[j]-d[j]): V.append((x[j]*Rc*math.cos(an+wv[j]*(1 if z<zt[j] else 0)),x[j]*Rc*math.sin(an+wv[j]*(1 if z<zt[j] else 0)),z))
        F+=[[c0+2*j,c0+2*j+1,c0+2*j+3,c0+2*j+2] for j in range(13)]
    o=mesh(f'gills_{i}',V,F,GM);o.parent=E;return E,ox,oz
def shoot(k,mm):
    """one moss stem with overlapping pointed leaves"""
    r=np.random.default_rng(k);H=r.uniform(.0055,.0105);n=int(H*7500);V=[];F=[];A=[];bx,by=r.normal(0,.0025,2)
    for i in range(n):
        u=(i+1)/n;c=np.array([bx*u*u,by*u*u,H*u]);a=i*2.4;d=np.array([math.cos(a),math.sin(a),0]);s=np.array([-d[1],d[0],0]);l=.0019*(1.15-.55*u)*r.uniform(.8,1.15);w=l*.20;up=.35+1.2*u**3;p1=c+d*l*.45+UP*l*.30*up;p2=c+d*l*(1-.35*u**3)+UP*l*(.35+.75*u**2)*up*.8;q=len(V);V+=[c-s*w*.5,c+s*w*.5,p1+s*w,p1-s*w,p2,p2];F+=[[q,q+1,q+2,q+3],[q+3,q+2,q+4,q+5]];A+=[u]*6
    q=len(V);V+=[(-.00012,0,-.004),(.00012,0,-.004),(bx+.00005,by,H),(bx-.00005,by,H)];F.append([q,q+1,q+2,q+3]);A+=[.1]*4;return mesh('mossp',V,F,mm,False,{'hgt':A},linked=False)
def dead_leaf(k,m,L=.055):
    r=np.random.default_rng(k);nu,nv=90,60;u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(-1,1,nv));u,v=u.ravel(),v.ravel();w=L*.32*np.sin(np.pi*u**.85)**.75*(1+.06*np.abs(np.sin(u*26)))+.0004;x=u*L;y=v*w;side=np.abs(((u*L-np.abs(y)*.8)*170)%1-.5)*2;vein=np.clip(np.exp(-(np.abs(y)/.0005)**2)+.6*np.exp(-((1-side)/.12)**2),0,1);q=np.stack([u,v,0*u+k],1);z=np.abs(y)*r.uniform(-.2,.5)+r.uniform(.2,.7)*(u-.5)**2*L+fbm(q,2.2,3)*.007+r.uniform(-1,1)*u*v*.012-.0003*vein;return mesh('leafp',np.stack([x-L/2,y,z],1),gridf(nu,nv),m,attrs={'vein':vein},linked=False)
def build():
    rng=np.random.default_rng(12)
    CM=cap_mat('cap',(.130,.034,.007),(.46,.185,.050));m,t,o=mat.new('gill');co=t.obj();c=t.mix(t.noise(co,300,4),(.52,.37,.22),(.78,.62,.43));p=mat.fin(t,o,c,t.rng(t.noise(co,200),.3,.7,.5,.7));mat.add_translucent(t,o,p,(.95,.66,.38),.45);GM=m
    m,t,o=mat.new('stipe');co=t.pos();c=t.mix(t.noise(t.scale(co,(900,900,40)),1.,5,.65),(.20,.115,.06),(.60,.47,.33));c=t.tone(c,.5,co,120,.7,1.25);p=mat.fin(t,o,c,t.rng(t.noise(co,300),.3,.7,.38,.6),t.bump(t.noise(t.scale(co,(1200,1200,50)),1.,4),.35,.0002),**{'Subsurface Weight':.35,'Subsurface Scale':.0012});p.inputs['Subsurface Radius'].default_value=(1.,.5,.25);SM=m
    spec=[((.004,-.010),.052,.0205,(1.35,.17),84),((-.026,.004),.036,.0150,(2.9,.30),66),((.030,.004),.035,.0135,(.9,.30),70),((-.008,-.022),.020,.0088,(4.4,.25),52),((.017,-.024),.0145,.0062,(5.2,.35),46),((-.046,.018),.026,.0120,(2.6,.35),72),((.052,.030),.044,.0165,(.6,.18),82)]
    caps=[mushroom(i,*s,(CM,GM,SM),20+i) for i,s in enumerate(spec)]
    # ----- soil under the moss
    m,t,o=mat.new('soil');co=t.pos();c=t.mix(t.noise(co,60,8,.7),(.010,.007,.004),(.065,.042,.024));c=t.mix(t.rng(t.noise(co,14,5),.40,.55),c,(.030,.045,.010));mat.fin(t,o,c,t.rng(t.noise(co,90),.3,.7,.7,.95),t.bump(t.noise(co,160,8,.72),.8,.002));n=420;gx,gy=np.meshgrid(np.linspace(-.6,.6,n),np.linspace(-.35,1.1,n));gx,gy=gx.ravel(),gy.ravel();mesh('forest_floor',np.stack([gx,gy,ground(gx,gy)],1),gridf(n,n),m)
    def on(x,y,dz=0): return np.stack([x,y,ground(x,y)+dz],1)
    def nrm(x,y,e=.002): g=np.stack([-(ground(x+e,y)-ground(x-e,y))/(2*e),-(ground(x,y+e)-ground(x,y-e))/(2*e),np.ones(len(x))],1);return g/np.linalg.norm(g,axis=1,keepdims=True)
    # ----- moss carpet
    m,t,o=mat.new('moss');h=t.attr('hgt');r=t.rand();co=t.pos();c=t.mix(t.rng(h,.15,.95),(.012,.022,.003),(.105,.175,.018));c=t.mix(t.mul(r,.5),c,(.19,.20,.030));c=t.mix(t.rng(t.noise(co,22,4),.45,.62,0,.45),c,(.13,.12,.022));p=mat.fin(t,o,c,t.rng(r,0,1,.42,.62));mat.add_translucent(t,o,p,t.mix(.4,c,(.36,.50,.05)),.42)
    N=88000;x=rng.uniform(-.24,.24,N);y=-.20+.62*rng.random(N)**1.25;pt=np.stack([x,y,0*x],1);k=fbm(pt,12,3)+.42>rng.uniform(-.25,.55,N)*.9;k&=np.min(np.stack([np.hypot(x-s[0][0],y-s[0][1])-s[2]*.14 for s in spec]),0)>0;x,y=x[k],y[k];n_=len(x);nn=nrm(x,y)+rng.normal(0,.20,(n_,3))*[1,1,.2];s=rng.uniform(.65,1.45,n_)*(1+.35*fbm(np.stack([x,y,0*x],1),18,2));scatter('moss',on(x,y,-.0012),align(nn,rng.uniform(0,6,n_)),np.stack([s,s,s*rng.uniform(.8,1.25,n_)],1),[shoot(k,m) for k in range(9)])
    # ----- litter
    m,t,o=mat.new('litter');co=t.obj();r=t.rand();v=t.attr('vein');c=t.mix(r,(.105,.042,.014),(.34,.165,.045));c=t.tone(c,.7,co,150,.55,1.35);c=t.mix(t.mul(v,.55),c,(.40,.25,.11));c=t.mix(t.rng(t.noise(co,210,6,.75),.60,.67,0,.8),c,(.022,.013,.008));p=mat.fin(t,o,c,t.rng(t.noise(co,120),.3,.7,.40,.72),t.bump(t.noise(co,600,5),.3,.0003));mat.add_translucent(t,o,p,t.mix(.4,c,(.70,.30,.05)),.25)
    n=70;x=rng.uniform(-.22,.24,n);y=rng.uniform(-.17,.42,n);k=np.hypot(x*.8,y)>.055;x,y=x[k],y[k];n=len(x);s=rng.uniform(.55,1.25,n);scatter('leaf_litter',on(x,y,.0085),align(nrm(x,y)+rng.normal(0,.28,(n,3)),rng.uniform(0,6,n)),np.stack([s,s,s],1),[dead_leaf(k,m) for k in range(6)])
    nd=tube('needle',[( -.022,0,0),(-.01,.0006,.0008),(.005,0,.0010),(.022,-.0012,.0)],[.0002,.00045,.00045,.00012],mat.plain('needle_mat',(.17,.075,.028),.5),6);n=360;x=rng.uniform(-.2,.2,n);y=rng.uniform(-.18,.35,n);scatter('needles',on(x,y,.0085),align(nrm(x,y)+rng.normal(0,.30,(n,3)),rng.uniform(0,6,n)),np.ones((n,3))*rng.uniform(.6,1.2,(n,1)),[nd])
    BK=mat.wood('twig',(.045,.030,.020),(.16,.115,.080),.75,axis=0,s=.3)
    for a_,b_,q in(((-.13,-.045),(.015,-.090),.0030),((.07,-.05),(.19,.05),.0024),((-.20,.10),(-.05,.16),.0045)): u=np.linspace(0,1,40);X=a_[0]+(b_[0]-a_[0])*u;Y=a_[1]+(b_[1]-a_[1])*u;pp=on(X,Y,.0095);pp[:,2]=pp[:,2].mean()+(pp[:,2]-pp[:,2].mean())*.25+.0025;pp+=np.stack([0*u,fbm(np.stack([u*3,0*u+q*900,0*u],1),1,3)*.004,0*u],1);tube('twig',pp,q*(1-.4*u)*(1+.12*np.sin(u*37)),BK,14)
    # ----- grass and ferns behind
    m,t,o=mat.new('green');r=t.rand();c=t.mix(r,(.020,.050,.008),(.085,.135,.022));p=mat.fin(t,o,c,t.rng(t.noise(t.obj(),40),.3,.7,.35,.55));mat.add_translucent(t,o,p,(.28,.42,.05),.45)
    def blade(k):
        r_=np.random.default_rng(k);h=r_.uniform(.09,.20);l=r_.uniform(.02,.10);V=[];n=16
        for i in range(n): u=i/(n-1);w=.0016*(1-u**2.2)+.00005;V+=[(-w,l*u*u,h*u*(1-.22*u)),(w,l*u*u,h*u*(1-.22*u))]
        return mesh('grassp',V,[[2*i,2*i+1,2*i+3,2*i+2] for i in range(n-1)],m,linked=False)
    n=260;x=rng.uniform(-.40,.40,n);y=rng.uniform(.10,.70,n);scatter('grass',on(x,y),np.stack([rng.normal(0,.15,n),rng.normal(0,.15,n),rng.uniform(0,6,n)],1),np.ones((n,3))*rng.uniform(.5,1.1,(n,1)),[blade(k) for k in range(6)])
    def fern(k):
        r_=np.random.default_rng(k);V=[];F=[];n=34;L=.26
        for i in range(n):
            u=i/n;c=np.array([0,L*u*.8,L*(.75*u-.55*u*u)]);pl=.075*math.sin(math.pi*(.12+.88*u)**.8)*(1-u*.35)+.004
            for sd in(-1,1):
                for j in range(9):
                    q=j/9;b=c+np.array([sd*pl*q,.25*pl*q,-.18*pl*q*q]);l=.0085*(1-q)+.0015;w=.0026*(1-q*.6)
                    for e in(-1,1): z=len(V);V+=[b,b+np.array([sd*w,e*l*.4,.0]),b+np.array([sd*w*1.3,e*l,-.001]),b+np.array([sd*w*2.,e*l*.35,.0])];F.append([z,z+1,z+2,z+3])
        return mesh('fernp',V,F,m,linked=False)
    n=14;x=np.r_[rng.uniform(-.42,-.14,7),rng.uniform(.34,.55,7)];y=rng.uniform(.26,.60,n);scatter('fern',on(x,y),np.stack([rng.normal(0,.15,n),rng.normal(0,.2,n),rng.uniform(-1.6,1.6,n)+math.pi*(rng.random(n)<.5)],1),np.ones((n,3))*rng.uniform(.7,1.25,(n,1)),[fern(k) for k in range(3)])
    # ----- trunks far behind, out of focus
    m,t,o=mat.new('bark');co=t.obj();c=t.mix(t.noise(t.scale(co,(1,1,.2)),16,8,.7),(.012,.010,.007),(.085,.065,.045));mat.fin(t,o,c,t.rng(t.noise(co,8),.3,.7,.8,.95),t.bump(t.noise(t.scale(co,(1,1,.2)),22,7),.8,.02))
    for x,y,r in((-.62,1.5,.13),(.35,1.9,.16),(1.05,1.6,.10),(-1.5,2.4,.2),(-.12,2.9,.14)): tube('trunk',[(x,y,-.1),(x+.02,y,.6),(x+.05,y+.02,1.6)],[r*1.25,r,r*.9],m,24)
    # ----- dew
    WA=mat.glass('dew',ior=1.33,smudge=0);S=sphere_points(1);nu=24;u,v=np.meshgrid(np.linspace(0,2*math.pi,nu,endpoint=False),np.linspace(.001,math.pi,14));D=mesh('_dew',np.stack([np.sin(v)*np.cos(u),np.sin(v)*np.sin(u),np.cos(v)*.92],-1).reshape(-1,3),gridf(nu,14,wrap=True),WA)
    n=900;x=rng.uniform(-.11,.11,n);y=rng.uniform(-.13,.09,n);s=np.exp(rng.normal(-7.75,.40,n)).clip(.00015,.0011);scatter('_dewdrops',on(x,y,0)+np.stack([0*x,0*x,rng.uniform(.006,.0125,n)],1),np.zeros((n,3)),np.stack([s,s,s],1),[D])
    bpy.context.view_layer.update();pts=[];sz=[]
    for i in range(4):
        o=bpy.data.objects[f'cap_{i}'];V=coords(o);Nn=normals(o);M=np.array(o.matrix_world);W=V@M[:3,:3].T+M[:3,3];k=np.nonzero((Nn[:,2]>.15)&(np.arange(len(V))<300*66))[0];j=np.random.default_rng(i).choice(k,20);pts.append(W[j]);sz.append(np.exp(np.random.default_rng(i).normal(-7.7,.45,20)).clip(.00015,.0011))
    pts,sz=np.concatenate(pts),np.concatenate(sz);scatter('_capdew',pts,np.zeros((len(pts),3)),np.stack([sz,sz,sz*.8],1),[D]);light()
def light():
    def sky(t,x,y,z,d):
        g=t.mix(t.rng(z,-.05,.75),(.050,.075,.022),(.42,.55,.36));sp=t.rng(t.noise(t.scale(d,(1,1,1.2)),7.5,3,.55),.56,.66);sp=t.mul(sp,t.rng(y,.0,.6),t.rng(z,-.02,.18));g=t.mix(t.rng(t.noise(d,3.,4),.4,.6),t.mix(.75,g,(.010,.017,.006)),g);return t.mix(sp,g,(3.6,3.3,1.7)),.62
    rig.world(sky);rig.sun(140,37,15.,angle=1.0,col=(1,.86,.62));rig.area((-.24,-.36,.10),(0,0,.04),(.35,.25),1.1,(.85,.95,1.))
