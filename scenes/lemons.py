"""food and cloth: lemons, one cut open, on an oak board with a linen napkin"""
import math, numpy as np, bpy
from mathutils import Matrix, Vector, Euler
from kit.geo import *
from kit import mat, rig
SIZES={'lemon_a':(.088,.064,.064),'oak_board':(.34,.215,.018)}
CAMS={'hero':dict(loc=(.055,-.52,.265),target=(.018,-.012,.024),lens=55,fstop=5.6,focus=(.045,-.050,.035)),
      'macro':dict(loc=(.030,-.215,.120),target=(.062,-.040,.034),lens=62,fstop=9,focus=(.060,-.060,.040)),
      'cloth':dict(loc=(-.22,-.33,.17),target=(-.105,-.055,.012),lens=70,fstop=8)}
DEVELOP=dict(ev=-.38,bloom=.25)
LINT_IGNORE=('_',)
TOP=.018
CONTACT={k:TOP for k in('lemon_a','lemon_b','lemon_c','half_a','half_b')}
MUST_SEE=('cut_face','napkin','blade','leaf_a')
def skin():
    m,t,o=mat.new('lemon_skin');co=t.obj();tip=t.attr('tip');pit=t.attr('pit')
    c=t.mix(t.rng(t.noise(co,28,5,.6),.3,.7),(.70,.45,.006),(.84,.60,.016));c=t.mix(t.mul(t.rng(t.m('ADD',tip,t.rng(t.noise(co,60,5),.3,.7,-.25,.25)),.45,1.1),.75),c,(.36,.38,.030))
    c=t.mix(t.mul(pit,.75),c,(.50,.27,.002));c=t.mix(t.rng(t.noise(co,48,8,.75,.6),.66,.72,0,.55),c,(.34,.17,.035))   # small scars
    b=t.bump(pit,.5,-.0004);b=t.bump(t.noise(co,900,4,.6),.25,.0001,b);p=mat.fin(t,o,c,t.m('ADD',t.rng(t.noise(co,70,5),.3,.7,.28,.44),t.mul(pit,-.06)),b,**{'Subsurface Weight':.30,'Subsurface Scale':.0024,'Coat Weight':.22,'Coat Roughness':.22});p.inputs['Subsurface Radius'].default_value=(1.,.55,.08);return m
def lemon(name,L=.088,D=.063,seed=1,cut=None,seg=(620,420)):
    """axis = x. cut: keep only x<cut"""
    nu,nv=seg;v=np.linspace(0,math.pi,nv);a=np.linspace(0,2*math.pi,nu,endpoint=False)
    if cut is not None: v=np.linspace(0,math.pi/2,nv)
    # profile: a full body, softly joined to a small nipple at the blossom end and a shorter neck at the stem end
    xb=L*.445;xs=np.linspace(-1,1,6001);xs=np.sign(xs)*(1-(1-np.abs(xs))**2)*L/2;B=D/2*np.maximum(1-np.abs(xs/xb)**2.15,0)**.53;tl=np.where(xs<0,.0055,.0075);Np=tl*np.maximum(1-np.maximum(np.abs(xs)-L*.40,0)**2/(L*.10)**2,0)**.5;sm=.0022;Rp=np.where(np.abs(xs)>L*.33,sm*np.logaddexp(B/sm,Np/sm)-sm*np.log(2)*np.exp(-(np.abs(xs)-L/2)**2/.002**2),B);Rp=np.maximum(Rp*np.minimum(1,((L/2-np.abs(xs))/.0016).clip(0)**.5),0)
    if cut is not None: k=xs<=1e-9;xs,Rp=xs[k],Rp[k]
    al=np.r_[0,np.cumsum(np.hypot(np.diff(xs),np.diff(Rp)))];u_=np.linspace(0,al[-1],nv);X=np.interp(u_,al,xs);R=np.maximum(np.interp(u_,al,Rp),1e-6);v=np.arccos(np.clip(-X/(L/2),-1,1))
    V=np.stack([np.repeat(X[:,None],nu,1),R[:,None]*np.cos(a),R[:,None]*np.sin(a)],-1).reshape(-1,3);n=V*[1/(L/2)**2,1/(D/2)**2,1/(D/2)**2];n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    q=V+seed*1.7;low=fbm(q,26,3)*.0016+fbm(q,75,3)*.00045;d,_=cells(V,.0021,seed,3);w=.75+.45*vn(q*320);pit=np.exp(-(d[:,0]/(.27*w))**2);hump=ss(.0,.35,d[:,1]-d[:,0])
    tip=np.exp(-(np.minimum(v,math.pi-v)/.30)**2) if cut is None else np.exp(-(v/.30)**2);tp=np.repeat(tip,nu);groove=.0005*tp*np.cos(np.tile(a,nv)*9+seed)
    fade=1 if cut is None else np.repeat(ss(math.pi/2,math.pi/2-.03,v),nu)
    V=V+n*(low+(-.00040*pit+.00015*hump)*(1-.6*tp)*fade+groove)[:,None];return mesh(name,V,gridf(nu,nv,wrap=True),bpy.data.materials['lemon_skin'],attrs={'tip':tp,'pit':pit*fade})
def cutface(D,seed=5,nr=230,na=1100):
    """the cross-section: rind, pith, ten segments of juice sacs"""
    r=np.linspace(0,1,nr);a=np.linspace(0,2*math.pi,na,endpoint=False);Rr,A=np.meshgrid(r,a,indexing='ij');rr,aa=Rr.ravel(),A.ravel();rg=np.random.default_rng(seed);N=10;b=np.sort((np.arange(N)+rg.normal(0,.10,N))/N*2*math.pi);w=np.stack([rr*np.cos(aa),rr*np.sin(aa),0*rr],1);wa=aa+fbm(w+3,3,3)*.05
    dl=np.min(np.abs((wa[:,None]-b[None]+math.pi)%(2*math.pi)-math.pi),axis=1)*rr;sg=((wa[:,None]-b[None])%(2*math.pi)).argmin(1)
    rin=.862+.012*fbm(w+9,4,2);core=.075+.02*fbm(w+5,6,2);corner=.10;ed=np.minimum(np.minimum(dl-.008-.009*rr,rin-rr),rr-core);seg=ss(0,.014,ed)*1.   # 1 inside a segment
    # sacs: teardrops running from the rim to the core
    cx=(b[sg]+math.pi/N);da=((wa-cx+math.pi)%(2*math.pi)-math.pi);S=np.stack([da*(.35+rr*.75)*23.,rr*7.5+.5*fbm(w+sg[:,None]*7.,7,2),sg*9.],1);d,i=cells(S,1.,seed+3,2);e=d[:,1]-d[:,0];sac=ss(0,.38,e);tone=np.random.default_rng(1).random(i.max()+1)[i[:,0]]
    rind=ss(.945,.965,rr);R=D/2;h=.0002*fbm(w,14,4)+seg*(.00036*sac-.00042+.0005*fbm(w+2,5,3))-.0006*(1-ss(.0,.06,rr))+.0002*(1-seg)*(1-rind)
    V=np.stack([0*rr+h,R*rr*np.cos(aa),R*rr*np.sin(aa)],1);o=mesh('cut_face',V,gridf(na,nr,wrap=True),None,attrs={'seg':seg,'sac':sac,'tone':tone,'rind':rind,'rad':rr})
    m,t,O=mat.new('lemon_flesh');co=t.obj();sg_,sc,tn,rd=[t.attr(k) for k in('seg','sac','tone','rind')];pu=t.mix(tn,(.72,.47,.035),(.86,.65,.11));pu=t.mix(t.rng(sc,0,.7,.62,0),pu,(.92,.76,.30));pi=t.mix(t.noise(co,420,4),(.74,.65,.40),(.84,.78,.58));c=t.mix(sg_,pi,pu);c=t.mix(rd,c,(.80,.50,.015))
    p=mat.fin(t,O,c,t.mix(sg_,(.55,)*3,(.09,)*3),t.bump(t.noise(co,1500,4),.12,.0001),**{'Subsurface Weight':.8,'Subsurface Scale':.006});t.l.new(t.mul(sg_,.22),p.inputs['Transmission Weight']);t.l.new(t.mul(sg_,.5),p.inputs['Coat Weight']);p.inputs['Coat Roughness'].default_value=.05;p.inputs['Subsurface Radius'].default_value=(1.,.62,.16);o.data.materials.append(m);return o
def rest(objs,loc,rot,z=TOP):
    """turn, then lower until the lowest vertex touches the support"""
    M=Euler([math.radians(a) for a in rot]).to_matrix();mn=min((coords(o)@np.array(M).T)[:,2].min() for o in objs)
    for o in objs: o.matrix_world=Matrix.Translation((loc[0],loc[1],z-mn-.0004))@M.to_4x4()
def leaf(name,L=.085,W=.034,curl=.018,fold=.35,seed=0):
    nu,nv=150,90;u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(-1,1,nv));u,v=u.ravel(),v.ravel();w=W/2*np.sin(np.pi*np.clip(u,0,1)**.82)**.85*(1-.12*u)+.0006;w=w*(1+.03*np.sin(u*95+seed)*(np.abs(v)>.8));x=u*L;y=v*w;ph=np.abs(v)*w/W*2
    side=np.abs(((u*L-np.abs(y)*.75)*105)%1-.5)*2;vein=np.exp(-(np.abs(v)*w/.0007)**2);sv=np.exp(-((1-side)/.10)**2)*ss(.02,.15,np.abs(v))*ss(1,.7,np.abs(v));z=np.abs(y)*fold-curl*(u**1.8)+.0015*np.sin(u*14+seed)*np.abs(v)**1.5+.0005*sv*0-.0005*vein-.00025*sv+.00035*(1-sv)*np.sin(side*3.1)*.5
    return mesh(name,np.stack([x,y,z],1),gridf(nu,nv),bpy.data.materials['leaf'],attrs={'vein':np.clip(vein+sv*.7,0,1)})
def build():
    rng=np.random.default_rng(5);skin()
    m,t,o=mat.new('leaf');co=t.obj();vn_=t.attr('vein');c=t.mix(t.rng(t.noise(co,60,6),.3,.7),(.012,.040,.006),(.035,.085,.012));c=t.mix(t.mul(vn_,.75),c,(.12,.19,.045));c=t.mix(t.rng(t.noise(co,110,7,.75),.67,.72,0,.8),c,(.16,.10,.03));p=mat.fin(t,o,c,t.rng(t.noise(co,90,5),.3,.7,.22,.40),t.bump(t.noise(co,700,4),.15,.0001),**{'Specular IOR Level':.4});mat.add_translucent(t,o,p,t.mix(.5,c,(.10,.20,.02)),.22)
    # ----- board
    WD=mat.wood('oak',(.155,.080,.036),(.42,.262,.140),.48,axis=0,s=.8,wear=.35)
    put(extrude('oak_board',outline([(-.17,-.1075,.026),(.17,-.1075,.026),(.17,.1075,.026),(-.17,.1075,.026)],12),TOP,WD,.0032,4),(.03,.02,0),(0,0,-7))
    # ----- lemons
    A=lemon('lemon_a',.090,.064,1);rest([A],(-.030,.045,0),(38,8,152));B=lemon('lemon_b',.083,.061,7);rest([B],(.050,.066,0),(-70,-5,18));C=lemon('lemon_c',.086,.063,13);rest([C],(.010,.098,0),(10,4,70),TOP)
    def half(n,sd,loc,rot):
        h=lemon(n,.088,.064,sd,cut=0,seg=(620,260));f=cutface(.064,sd+4);x=coords(h)[-620:,0].mean();V=coords(f);rr=np.hypot(V[:,1],V[:,2])/.032;rim=coords(h)[-620:];ang=np.arctan2(V[:,2],V[:,1]);ra=np.arctan2(rim[:,2],rim[:,1]);od=np.argsort(ra);Rm=np.interp(ang,ra[od],np.hypot(rim[od,1],rim[od,2]),period=2*math.pi);V[:,0]+=x;k=Rm*rr*1.0;V[:,1]=np.cos(ang)*k;V[:,2]=np.sin(ang)*k;set_coords(f,V);rest([h,f],loc,rot);return h,f
    half('half_a',21,(.062,-.046,0),(15,-67,-62));half('half_b',33,(.135,.030,0),(25,-38,-128))
    # ----- stem and leaves on lemon a
    M=A.matrix_world;tipw=np.array(M@Vector((.0455,0,0)));d=np.array((M.to_3x3()@Vector((1,0,0))));d/=np.linalg.norm(d);ST=mat.plain('stem',(.10,.12,.035),.6);P=[tipw-d*.004+d*.022*u+np.array([0,0,.006*u*u]) for u in np.linspace(0,1,14)];tube('stem',P,np.linspace(.0024,.0015,14),ST,12)
    e=P[-1];l1=leaf('leaf_a',.082,.036,.020,.30,1);put(l1,e-d*.004,(8,-22,196));l2=leaf('leaf_b',.068,.030,.012,.42,4);put(l2,e-d*.010,(-18,-30,128));l3=leaf('leaf_c',.074,.033,.006,.22,9);rest([l3],(.150,-.075,0),(4,2,35),TOP)
    # ----- seeds and drops of juice on the board
    SD=mat.plain('seed',(.72,.58,.34),.35)
    for x,y,r in((.108,-.074,20),(.122,-.058,140),(.082,-.083,75)): s=lathe('seed',[(1e-5,-.0045),(.0016,-.0032,.001),(.0024,0,.002),(.0019,.0028,.001),(1e-5,.0048)],SD,seg=40);put(s,(x,y,TOP+.0019),(90,0,r))
    WA=mat.glass('water',ior=1.33,smudge=0);DR=[]
    for k in range(5):
        S=sphere_points(1);n=36;u,v=np.meshgrid(np.linspace(0,2*math.pi,n,endpoint=False),np.linspace(0,1,14));r=np.sin(v*math.pi/2)**.8;h=np.cos(v*math.pi/2)*.40;w=1+.10*np.sin(u*2+k)+.06*np.sin(u*3+2*k);DR.append(mesh('_drop',np.stack([r*np.cos(u)*w,r*np.sin(u)*w,h],-1).reshape(-1,3),gridf(n,14,wrap=True),WA))
    p=np.concatenate([np.stack([rng.normal(.085,.030,46),rng.normal(-.066,.012,46),np.full(46,TOP+.00005)],1)]);n=len(p);s=np.exp(rng.normal(-7.0,.55,n)).clip(.0003,.0028);scatter('_juice',p,np.stack([0*s,0*s,rng.uniform(0,6,n)],1),np.stack([s,s,s*.7],1),DR)
    for o,num,sd in((A,70,3),(B,55,4)):
        V=coords(o);N_=normals(o);R=np.array(o.matrix_world.to_3x3());V=V@R.T+np.array(o.matrix_world.translation);N_=N_@R.T;q=np.nonzero((N_[:,2]>.1)&(N_[:,1]<.5))[0];i=np.random.default_rng(sd).choice(q,num);s=np.exp(np.random.default_rng(sd).normal(-7.35,.55,num)).clip(.0002,.0017);scatter('_drops',V[i],align(N_[i],rng.uniform(0,6,num)),np.stack([s,s,s],1),DR,sd)
    knife();napkin();table();light()
def knife():
    ST=mat.metal('steel',(.56,.56,.57),.20,brushed=(60,1400,1400),dirt=.35);HD=mat.wood('handle',(.020,.010,.006),(.085,.040,.020),.38,axis=0,s=.45,wear=.4);BR=mat.metal('rivet',(.66,.52,.28),.25);E=bpy.data.objects.new('knife',None);link(E);E.location=(.075,-.130,.0100);E.rotation_euler=(math.radians(-1.0),math.radians(-2.2),math.radians(168))
    n=140;x=np.linspace(0,.098,n);u=x/.098;sp=.0095-.0095*np.clip((u-.45)/.55,0,1)**2.4;ed=-.0095+.0095*np.clip((u-.30)/.70,0,1)**3.2;th=.0009*(1-u*.6)
    prof=np.array([(1,-.6),(1,.0),(.98,.6),(.22,.78),(0,.0),(.22,-.78),(.98,-.62)]);prof=np.array([(1.,-.75),(1.,.75),(.25,.70),(.10,.25),(0,.02),(0,-.02),(.10,-.25),(.25,-.70)]);V=np.stack([np.repeat(x[:,None],8,1),ed[:,None]+(sp-ed)[:,None]*prof[:,0],th[:,None]*prof[:,1]],-1).reshape(-1,3);o=mesh('blade',V,gridf(8,n,wrap=True),ST);o.parent=E;b=o.modifiers.new('b','BEVEL');b.width=.00018;b.segments=2;b.limit_method='ANGLE';b.angle_limit=math.radians(28)
    o=rbox('bolster',(.007,.0200,.0110),ST,.0022,4);put(o,(-.0025,0,0),parent=E)
    pts=outline([(-.105,-.0105,.008),(-.004,-.0092,.002),(-.004,.0098,.002),(-.060,.0078,.03),(-.105,.0112,.008)],10);o=extrude('grip',pts,.0145,HD,.0030,4);put(o,(0,0,-.00725),parent=E)
    for k in(-.024,-.052,-.084): o=lathe('rivet',[(1e-5,-.0074),(.0030,-.0074,.0003),(.0030,.0074,.0003),(1e-5,.0076)],BR,seg=40);put(o,(k,0,0),parent=E)
def napkin():
    n,mm=126,101;W,H=.50,.40;u,v=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,mm));u,v=u.ravel(),v.ravel();p=np.stack([u,v,0*u],1);x=(u-.5)*W*.90;y=(v-.5)*H*.94;z=.034+.022*fbm(p,2.2,2)+.011*np.sin(u*13+3*v+1.5*np.sin(v*5))+.004*np.sin(v*9+2*u);a=math.radians(24);V=np.stack([x*math.cos(a)-y*math.sin(a)-.215,x*math.sin(a)+y*math.cos(a)-.010,z],1)
    m,t,o=mat.new('linen');U=t.attr('cu');Q=t.attr('cv');co=t('CombineXYZ',{0:U,1:Q,2:0.}).outputs[0]
    wob=t.m('ADD',t.mul(t.m('SUBTRACT',t.noise(t.scale(co,(900,14,1)),1.,3),.5),.0011),0.);wob2=t.mul(t.m('SUBTRACT',t.noise(t.scale(co,(14,900,1)),1.,3),.5),.0011);k=2*math.pi/.00072;a_=t.m('SINE',t.mul(t.m('ADD',U,wob2),k));b_=t.m('SINE',t.mul(t.m('ADD',Q,wob),k));chk=t.m('SINE',t.mul(U,k/2));ov=t.m('MULTIPLY',t.m('SIGN',t.m('SINE',t.mul(U,k/1.))),1.)
    h=t.m('MAXIMUM',t.mul(t.m('ADD',a_,1.),t.m('ADD',t.mul(b_,.35),1.)),t.mul(t.m('ADD',b_,1.),t.m('SUBTRACT',1.,t.mul(a_,.35))));slub=t.rng(t.noise(t.scale(co,(10,1300,1)),1.,3,.6),.55,.70);slub2=t.rng(t.noise(t.scale(co,(1300,10,1)),1.,3,.6),.55,.70);hh=t.m('ADD',h,t.m('ADD',t.mul(slub,.8),t.mul(slub2,.8)))
    c=t.mix(t.rng(hh,.2,2.6),(.36,.325,.265),(.70,.665,.585));c=t.tone(c,.5,co,8,.82,1.12);st=t.m('MAXIMUM',t.mul(t.rng(Q,.030,.0304),t.rng(Q,.0374,.037)),t.mul(t.rng(Q,.041,.0414),t.rng(Q,.0432,.0428)));st=t.m('MAXIMUM',st,t.m('MAXIMUM',t.mul(t.rng(Q,.3626,.363),t.rng(Q,.3704,.370)),t.mul(t.rng(Q,.3568,.3572),t.rng(Q,.359,.3586))));c=t.mix(t.mul(st,.85),c,t.mix(t.rng(hh,.2,2.6),(.030,.055,.105),(.085,.135,.215)))
    p_=mat.fin(t,o,c,t.rng(hh,.2,2.6,.95,.80),t.bump(hh,.55,.00022),**{'Sheen Weight':.25,'Sheen Roughness':.5,'Specular IOR Level':.25});mat.add_translucent(t,o,p_,c,.12)
    ob=mesh('napkin',V,gridf(n,mm),m,attrs={'cu':u*W,'cv':v*H});sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=48
    col=[]
    pl=mesh('_floor',[[-1,-1,0],[1,-1,0],[1,1,0],[-1,1,0]],[[0,1,2,3]]);col.append(pl);b=rbox('_boardcol',(.34,.215,TOP),None,.004,2);put(b,(.03,.02,TOP/2),(0,0,-7));col.append(b)
    for c_ in col: k=c_.modifiers.new('c','COLLISION');c_.collision.thickness_outer=.0012;c_.collision.cloth_friction=18;c_.collision.damping=.8
    cl=ob.modifiers.new('cl','CLOTH');s=cl.settings;s.quality=5;s.mass=.20;s.tension_stiffness=30;s.compression_stiffness=30;s.shear_stiffness=12;s.bending_stiffness=1.1;s.air_damping=3.;cs=cl.collision_settings;cs.collision_quality=2;cs.distance_min=.0012;cs.use_self_collision=True;cs.self_distance_min=.0014;cl.point_cache.frame_end=48
    def sim():
        for f in range(1,49): sc.frame_set(f)
        e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());return coords(e)
    R=cached('napkin',sim,V);ob.modifiers.clear();sc.frame_set(1);R=R.astype(float);R[:,2]=np.maximum(R[:,2],.0004)
    # hem: the border is folded double
    e_=np.minimum(np.minimum(u*W,(1-u)*W),np.minimum(v*H,(1-v)*H));set_coords(ob,R);N_=normals(ob);set_coords(ob,R+N_*(.0005*ss(.0095,.0085,e_)-.0006*np.exp(-((e_-.0095)/.0009)**2))[:,None])
    q=ob.modifiers.new('ss','SUBSURF');q.levels=q.render_levels=3;q=ob.modifiers.new('so','SOLIDIFY');q.thickness=.0007;q.offset=0
    for c_ in col: bpy.data.objects.remove(c_)
def table():
    m,t,o=mat.new('stone_top');co=t.obj();c=t.mix(t.rng(t.noise(co,3.2,9,.68,.5),.3,.7),(.075,.088,.098),(.185,.198,.205));c=t.tone(c,.6,co,38,.7,1.25);c=t.mix(t.rng(t.noise(co,16,10,.8,1.2),.60,.66,0,.5),c,(.30,.30,.285));p=t.rng(t.voro(co,170,'F1'),.0,.16,1,0);p=t.mul(p,t.rng(t.noise(co,40,4),.5,.62));c=t.mix(p,c,(.03,.033,.035));b=t.bump(p,.6,-.0006);b=t.bump(t.noise(co,260,6,.7),.3,.0003,b);mat.fin(t,o,c,t.rng(t.noise(co,22,7,.7),.3,.7,.34,.62),b);put(rbox('worktop',(2.6,1.5,.04),m,.003,3),(0,.25,-.02))
    m,t,o=mat.new('plaster');co=t.obj();c=t.mix(t.rng(t.noise(co,2.2,8,.65),.3,.7),(.11,.105,.095),(.215,.205,.185));mat.fin(t,o,c,t.rng(t.noise(co,9,5),.3,.7,.82,.95),t.bump(t.noise(co,14,8,.7),.4,.004));put(rbox('wall',(4,.05,2.4),m,.002,2),(0,1.05,.9))
def light():
    rig.room(warm=(.16,.13,.10),cool=(.30,.36,.44),s=.30)
    for i in range(2):
        for j in range(3): rig.area((-.92+.16*i,.42-.50*i,.34+.36*j),(.02,0,.03),(.45,.31),10.,(.88,.94,1.))
    rig.area((.75,-.5,.5),(.03,0,.04),(.6,.6),.9,(1,.86,.70))
