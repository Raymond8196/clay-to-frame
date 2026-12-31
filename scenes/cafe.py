"""an afternoon cafe table: cappuccino, croissant, iced latte, book and glasses, chamomile"""
import math, numpy as np, bpy
from mathutils import Matrix, Vector
from kit.geo import *
from kit import mat, rig
ASPECT=3/2
SIZES={'saucer':(.156,.156,.019),'cup':(.098,.098,.062),'croissant':(.150,.085,.058),'tumbler':(.076,.076,.135)}
CONTACT={'saucer':0.,'plate':0.,'tumbler':0.,'vase':0.,'cover_bottom':0.}
MUST_SEE=('cup','latte','croissant','tumbler','iced','cover_top','spoon')
CAMS={'hero':dict(loc=(.035,-.70,.285),target=(.005,.03,.052),lens=50,fstop=5.,focus=(-.045,-.085,.055)),
      'cup':dict(loc=(-.10,-.36,.215),target=(-.050,-.060,.050),lens=62,fstop=6.3,focus=(-.055,-.085,.060)),
      'croissant':dict(loc=(.10,-.26,.150),target=(.136,-.010,.030),lens=62,fstop=7.1,focus=(.134,-.030,.045))}
DEVELOP=dict(ev=.0,bloom=.45);BOUNCES=10;LINT_IGNORE=('_','room','flake','petal')
D2R=math.radians
def glaze(name,col,speck=.5):
    m,t,o=mat.new(name);co=t.obj();c=t.tone(t.mix(0.,col,(0,0,0)),.35,co,34,.88,1.08);c=t.mix(t.rng(t.noise(co,1100,2),.70,.735,0,speck),c,(.10,.065,.04));mat.fin(t,o,c,t.rng(t.noise(co,45,6),.3,.7,.12,.26),t.bump(t.noise(co,95,4),.06,.0004),**{'Subsurface Weight':.12,'Subsurface Scale':.0025,'Coat Weight':.3,'Coat Roughness':.05});return m
# ------------------------------------------------------------------ coffee
def latte(R,z,E):
    nr,na=230,900;r=np.linspace(0,1,nr);a=np.linspace(0,2*math.pi,na,endpoint=False);rr,aa=[g.ravel() for g in np.meshgrid(r,a,indexing='ij')];x,y=rr*np.cos(aa),rr*np.sin(aa);p=np.stack([x,y,0*x],1);wx,wy=x+.040*fbm(p,2.6,3)+.02,y+.036*fbm(p+7,2.6,3)
    # rosetta: milk laid down in arcs, then dragged into leaves by one stroke up the middle
    Y=(wy+.70)/1.38;ax=np.abs(wx);env=.60*np.sin(np.pi*np.clip(Y,0,1)**.80)**.72*(1-.18*Y);ph=(wy+.62*ax**.85-.34*np.exp(-(ax/.055)**2))*(3.9+.8*Y);tri=np.abs((ph%1)*2-1);duty=.40+.16*Y;leaf=ss(duty-.12,duty+.14,1-tri-.35*ss(.10,0,env-ax))*ss(0,.05,env-ax)*(Y>0)*(Y<1)
    hx,hy=wx/.23,(wy-.50)/.21;heart=ss(.12,-.10,(hx**2+(hy-.62*np.abs(hx)**.72)**2)-1.0);stem=ss(.022,.010,ax)*ss(-.78,-.70,wy)*ss(.58,.46,wy);milk=np.clip(np.maximum(leaf,heart)*(1-.0*stem)+stem*.9,0,1);milk=milk*(1-ss(.90,.97,rr));halo=np.clip(1-np.abs(milk-.5)*2,0,1)
    d,_=cells(p,.026,4,2);bub=np.exp(-(d[:,0]/.30)**2)*(ss(.86,.97,rr)*.9+(fbm(p,9,2)>.42)*.35);z_=.00022*milk+.0003*ss(.93,1.0,rr)-.00022*bub
    o=mesh('latte',np.stack([x*R,y*R,z+z_],1),gridf(na,nr,wrap=True),None,attrs={'milk':milk,'halo':halo,'bub':bub,'rad':rr});m,t,O=mat.new('crema');co=t.obj();mk,ha,bu,ra=[t.attr(k) for k in('milk','halo','bub','rad')]
    cr=t.mix(t.rng(t.noise(co,150,7,.7),.3,.7),(.205,.075,.018),(.40,.185,.058));cr=t.mix(t.rng(ra,.80,1.),cr,(.17,.060,.015));mi=t.mix(t.rng(t.noise(co,260,5),.3,.7),(.76,.60,.42),(.86,.73,.56));c=t.mix(mk,cr,mi);c=t.mix(t.mul(ha,.35),c,(.52,.27,.10));c=t.mix(t.mul(bu,.55),c,(.62,.40,.20));mat.fin(t,O,c,t.rng(t.noise(co,700,3),.3,.7,.26,.40),t.bump(t.noise(co,2600,3),.15,.00005),**{'Subsurface Weight':.5,'Subsurface Scale':.0016,'Coat Weight':.25,'Coat Roughness':.12});o.data.materials.append(m);o.parent=E;return o
def coffee():
    E=bpy.data.objects.new('_cupset',None);link(E);E.location=(-.055,-.070,0);E.rotation_euler=(0,0,D2R(14));G=glaze('stoneware',(.70,.655,.575),.55)
    def L(n,P,m=G,**k): o=lathe(n,P,m,seg=200,**k);o.parent=E;return o
    L('saucer',[(1e-5,.0030),(.026,.0030,.001),(.0275,0,.0008),(.0315,0,.0010),(.0330,.0030,.0015),(.060,.0075,.012),(.0775,.0165,.003),(.0780,.0188,.0010),(.0762,.0190,.0010),(.058,.0110,.012),(.0355,.0070,.004),(.0300,.0062,.001),(.0285,.0050,.0006),(1e-5,.0050)])
    z=.0052;L('cup',[(1e-5,z+.0035),(.0225,z+.0035,.0008),(.0235,z,.0007),(.0268,z,.0009),(.0282,z+.0042,.0015),(.0425,z+.0190,.016),(.0485,z+.0420,.014),(.0490,z+.0605,.0012),(.0480,z+.0618,.0009),(.0466,z+.0605,.0010),(.0455,z+.0420,.014),(.0395,z+.0210,.015),(.0200,z+.0075,.006),(1e-5,z+.0070)])
    a=np.linspace(-1.50,1.50,70);X=.0430+.0280*np.cos(a)**.72;Z=z+.0375+.0185*np.sin(a)-.0035*np.cos(a);e=np.linspace(0,1,70);X[:6]-=np.linspace(.005,0,6);w=.0037+.0013*np.exp(-(e/.10)**2)+.0013*np.exp(-((e-1)/.10)**2);h=tube('handle',np.stack([X,0*X,Z],1),w,G,24);h.parent=E
    latte(.0463,z+.0520,E);sp=spoon();sp.parent=E;sp.location=(.004,-.0585,.0163);sp.rotation_euler=(0,D2R(4.2),D2R(-4))
    # a dried drip on the saucer
    m,t,o=mat.new('coffee_stain');co=t.obj();mat.fin(t,o,t.mix(t.noise(co,400,4),(.16,.065,.02),(.30,.14,.05)),t.rng(t.noise(co,300),.3,.7,.12,.3))
    u=np.linspace(0,2*math.pi,40,endpoint=False)
    for x,y,r in((-.046,-.030,.0031),(-.052,-.020,.0016),(-.0405,-.041,.0011)): q=np.linspace(0,1,7);V=np.stack([np.outer(q,np.cos(u))*r*(1+.12*np.sin(3*u+x*900)),np.outer(q,np.sin(u))*r,np.repeat((.00035*np.sqrt(np.clip(1-q**2,0,1)))[:,None],40,1)],-1).reshape(-1,3);b=mesh('drip',V,gridf(40,7,wrap=True),m);b.parent=E;b.location=(x,y,.0090+.0*r);b.rotation_euler=(D2R(9)*(-y/.055),D2R(9)*(x/.055),0)
def spoon():
    n,k=150,28;u=np.linspace(0,1,n);x=-.030+u*.140;bw=.0148*np.sqrt(np.clip(1-((x+.004)/.0262)**2,0,1))**.95;hw=.0021+.0033*ss(.45,1,u)**1.5;nk=np.where(x>-.004,.0020*(1-ss(.012,.05,x))+hw*ss(.012,.05,x),0);w=.0010*np.logaddexp(bw/.0010,nk/.0010)-.0010*np.log(2)*np.exp(-((x+.030)/.004)**2);w=np.maximum(w,.0002);w[-6:]*=np.linspace(1,.45,6)**.5;zc=.0105*ss(.014,.055,x)-.0040*ss(.055,.11,x);v=np.linspace(-1,1,k);deep=.0062*np.clip(1-((x+.004)/.0262)**2,0,1)
    V=np.stack([np.repeat(x[:,None],k,1),w[:,None]*v,zc[:,None]-deep[:,None]*(1-v**2)+.0005*(1-v**2)*(x[:,None]>.03)],-1).reshape(-1,3);o=mesh('spoon',V,gridf(k,n),mat.metal('steel',(.66,.655,.64),.13,dirt=.25));s=o.modifiers.new('s','SOLIDIFY');s.thickness=.0013;s.offset=0;b=o.modifiers.new('b','BEVEL');b.width=.0005;b.segments=3;b.limit_method='ANGLE';b.angle_limit=D2R(50);return o
# ------------------------------------------------------------------ croissant
def croissant():
    nu,na=900,520;u=np.linspace(0,1,nu);a=np.linspace(0,2*math.pi,na,endpoint=False);uu,aa=[g.ravel() for g in np.meshgrid(u,a,indexing='ij')];th=(u-.5)*2.30;Rs=.0740;C=np.stack([Rs*np.sin(th),Rs*np.cos(th)-Rs*.70,0*th],1);T=np.stack([np.cos(th),-np.sin(th),0*th],1);O=np.stack([np.sin(th),np.cos(th),0*th],1)
    c=np.abs(uu-.5)*2;sgn=np.sign(uu-.5);body=.0295*np.clip(1-c**1.75,0,1)**.80*(1+.10*np.exp(-(c/.30)**2))+.0052*np.sqrt(np.clip(1-c**14,0,1))
    # rolled dough: each turn steps down toward the tip; its edge runs slightly slanted round the body
    q0=np.stack([uu*6,np.cos(aa),np.sin(aa)],1);turn=c*3.55+.17*np.cos(aa+sgn*.9)*sgn+.09*fbm(q0,.8,3)+.42;k=np.floor(turn);f=turn-k;step=ss(-.05,.62,f)*(1-ss(.955,1.,f));lam=np.sin((f*7+.3*fbm(q0+5,2,2))*2*math.pi)*ss(.45,.95,f);edge=np.exp(-((f-.965)/.025)**2)*.8+np.exp(-((f-.02)/.07)**2)
    q=np.stack([uu*9,np.cos(aa)*1.4,np.sin(aa)*1.4],1);r=body*(.86+.17*step)+.00026*lam*(1-c)+.0009*fbm(q,.8,3)*(1-.6*c)+.00030*fbm(q,6,3)+.00022*fbm(q,19,4)-.00045*np.clip(ridged(np.stack([uu*30,np.cos(aa)*2.2,np.sin(aa)*2.2],1),1.3,4)-.55,0,1)*(1-c);bl,_=cells(q,.55,8,2);r=r+.0004*np.exp(-(bl[:,0]/.35)**2)*(fbm(q+3,1.5,2)>.1)
    si,co_=np.sin(aa),np.cos(aa);up=np.where(si>0,.92,.72)*si;V=np.repeat(C,na,0)+np.repeat(O,na,0)*(r*co_*1.06)[:,None]+np.array([0,0,1.])*(r*up)[:,None];V[:,2]+=.0*V[:,2];mn=np.percentile(V[:,2],2);V[:,2]=np.where(V[:,2]<mn+.004,mn+.004*np.tanh((V[:,2]-mn)/.004)*.6+.0,V[:,2]);V[:,2]-=V[:,2].min()
    brown=np.clip(.44+.40*si+.34*(step-.55)-.40*c**3*0+.25*fbm(q,1.3,4),0,1);o=mesh('croissant',V,gridf(na,nu,wrap=True),None,attrs={'brown':brown,'edge':np.clip(edge*(1-.6*c),0,1),'lam':.5+.5*lam})
    m,t,O_=mat.new('pastry');p=t.obj();b=t.m('ADD',t.attr('brown'),t.rng(t.noise(p,120,7,.7),.3,.7,-.16,.16));c_=t.mix(t.rng(b,.10,.45),(.74,.47,.19),(.56,.250,.060));c_=t.mix(t.rng(b,.45,.85),c_,(.285,.088,.018));c_=t.mix(t.rng(b,.90,1.2),c_,(.095,.026,.008));c_=t.mix(t.mul(t.attr('edge'),.62),c_,(.78,.54,.25));c_=t.mix(t.rng(t.noise(p,310,6,.75),.60,.70,0,.30),c_,(.80,.55,.27));c_=t.mix(t.rng(t.noise(p,170,7,.75),.62,.70,0,.6),c_,(.12,.035,.009));c_=t.mix(t.mul(t.rng(t.attr('lam'),.35,.0),.35),c_,(.20,.07,.018));mat.fin(t,O_,c_,t.rng(t.noise(p,140,7,.7),.3,.7,.29,.56),t.bump(t.noise(p,1300,6,.72),.45,.00035,t.bump(t.voro(p,420,'SMOOTH_F1'),.45,-.0006,t.bump(t.noise(p,230,7,.70),.6,.0009))),**{'Subsurface Weight':.18,'Subsurface Scale':.0018,'Coat Weight':.22,'Coat Roughness':.24});o.data.materials.append(m)
    put(o,(.134,-.006,.0084),(0,0,-16));rg=np.random.default_rng(6);FL=[]
    for i in range(6):
        g=np.linspace(-1,1,14);X,Y=[z.ravel() for z in np.meshgrid(g,g)];w=.75+.25*fbm(np.stack([X+i*5,Y,0*X],1),1.2,3);z=.35*X**2*rg.uniform(-1,1)+.25*fbm(np.stack([X,Y,0*X+i],1),1.4,3);FL.append(mesh('flakep',np.stack([X*w,Y*w*rg.uniform(.4,.8),z],1),gridf(14,14),m,attrs={'brown':np.full(196,rg.uniform(.2,.8)),'edge':0*X,'lam':0*X+.5},linked=False))
    n=95;an=rg.uniform(0,6.28,n);d=np.abs(rg.normal(.060,.024,n));P=np.stack([.134+d*np.cos(an),-.006+d*np.sin(an)*.95,0*d],1);rp=np.hypot(P[:,0]-.134,P[:,1]+.002);P[:,2]=np.where(rp<.070,.0088,np.where(rp<.098,.0095+(rp-.070)*.32,.0012));s=np.exp(rg.normal(-6.55,.55,n)).clip(.0004,.0042);scatter('flakes',P,np.stack([rg.normal(0,.25,n),rg.normal(0,.25,n),an],1),np.stack([s,s,s],1),FL)
# ------------------------------------------------------------------ glass
def iced():
    E=bpy.data.objects.new('_glass',None);link(E);E.location=(-.172,.112,0);G=mat.clear('tumbler_glass',(.985,.995,.99),1.5,.35)
    o=lathe('tumbler',[(1e-5,.0012),(.0270,0,.002),(.0320,0,.0035),(.0345,.012,.02),(.0380,.1335,.0008),(.0374,.1350,.0006),(.0364,.1338,.0006),(.0325,.014,.006),(.0290,.0105,.004),(1e-5,.0100)],G,seg=200);o.parent=E
    R=lambda z:np.interp(z,[.0100,.0145,.1335],[.0292,.0326,.0364])
    z=np.linspace(.0101,.1120,90);P=[(1e-5,.0101)]+[(float(R(q))+.00012,float(q)) for q in z]+[(float(R(.1120))-.0008,.1118),(1e-5,.1116)];l=lathe('iced',P,None,seg=200,seg_f=1);l.parent=E
    m,t,O=mat.new('milk_coffee');co=t.obj();q=t.scale(co,(1,1,.45));w=t.m('ADD',t.xyz(co)[2],t.rng(t.noise(q,46,6,.62,1.4),.3,.7,-.024,.024));w=t.m('ADD',w,t.rng(t.noise(t.scale(co,(1,1,.22)),120,5,.6,1.),.3,.7,-.010,.010));c=t.mix(t.rng(w,.022,.050),(.80,.66,.49),(.52,.285,.125));c=t.mix(t.rng(w,.050,.088),c,(.165,.058,.017));c=t.mix(t.rng(w,.090,.112),c,(.085,.027,.009));mat.fin(t,O,c,t.rng(t.noise(co,200),.3,.7,.08,.18),**{'Subsurface Weight':.7,'Subsurface Scale':.006});l.data.materials.append(m)
    I=mat.clear('ice',(.97,.985,.99),1.31,.0);rg=np.random.default_rng(2)
    for x,y,zz,rot in((-.012,-.012,.1130,(12,24,20)),(.015,-.008,.1165,(38,-14,65)),(.001,.015,.1125,(-20,10,40)),(-.017,.012,.1200,(55,20,10)),(.013,.013,.1050,(8,60,0))):
        b=rbox('ice',(.0215,.0205,.0200),I,.0042,5);sb=b.modifiers.new('ss','SUBSURF');sb.levels=sb.render_levels=2;V=coords(b);set_coords(b,V+np.stack([fbm(V+k*3+x,60,3) for k in range(3)],1)*.0011);b.parent=E;b.location=(x,y,zz);b.rotation_euler=[D2R(v) for v in rot]
    ST=mat.metal('straw',(.72,.52,.30),.20,brushed=(1800,1800,30));s=tube('straw',[(.012,.004,.030),(.0215,.010,.150),(.0295,.015,.215)],.0031,ST,28,cap=False);s.parent=E;so=s.modifiers.new('s','SOLIDIFY');so.thickness=.0004
    WA=mat.clear('dew',(1,1,1),1.33,0.,.96);DR=[]
    for k in range(4): n=26;u,v=np.meshgrid(np.linspace(0,2*math.pi,n,endpoint=False),np.linspace(0,1,10));r=np.sin(v*math.pi/2)**.8;w=1+.12*np.sin(u*2+k)+.07*np.sin(3*u+k);DR.append(mesh('_dewp',np.stack([r*np.cos(u)*w,r*np.sin(u)*w*1.15,np.cos(v*math.pi/2)*.42],-1).reshape(-1,3),gridf(n,10,wrap=True),WA))
    n=1500;a=rg.uniform(0,6.28,n);zz=.010+.108*rg.random(n)**.9;s=np.exp(rg.normal(-7.75,.50,n)).clip(.00016,.0017);rr=np.interp(zz,[.012,.1335],[.0345,.0380]);P=np.stack([rr*np.cos(a),rr*np.sin(a),zz],1)+np.array([-.172,.112,0]);N=np.stack([np.cos(a),np.sin(a),0*a-.03],1);scatter('_dew',P,align(N,math.pi/2),np.stack([s,s,s],1),DR)
    # wet ring where it stood before
    m2=mat.clear('ring_water',(1,1,1),1.33,0.,.97);u=np.linspace(0,2*math.pi,220);u=u[(u<4.3)|(u>4.9)];rad=.0009*(1+.7*fbm(np.stack([np.cos(u)*2,np.sin(u)*2,0*u],1),1.5,3)).clip(.2,2.);o=tube('_wetring',np.stack([-.122+.0315*np.cos(u),.150+.0315*np.sin(u),0*u],1),rad,m2,10);o.scale=(1,1,.35)
# ------------------------------------------------------------------ book and glasses
def book():
    E=bpy.data.objects.new('_book',None);link(E);E.location=(.170,.205,0);E.rotation_euler=(0,0,D2R(-13));W,H,T=.128,.188,.021;m,t,o=mat.new('bookcloth');co=t.obj();q=t.xyz(co);k=2*math.pi/.00062;wv=t.m('ADD',t.m('SINE',t.mul(q[0],k)),t.m('SINE',t.mul(q[1],k)));e=t.edge(.0016,.02,.30,co,120);c=t.mix(t.rng(t.noise(co,55,6),.3,.7),(.040,.082,.078),(.066,.120,.112));c=t.mix(t.rng(wv,-1.6,1.6,.35,0),c,(.012,.026,.026));c=t.mix(t.mul(e,.7),c,(.20,.25,.22));mat.fin(t,o,c,t.rng(wv,-2,2,.92,.74),t.bump(wv,.5,.00012),**{'Sheen Weight':.15});CL=m
    m,t,o=mat.new('pages');co=t.obj();z=t.xyz(co)[2];l=t.noise(t.scale(co,(6,6,9000)),1.,3,.7);c=t.mix(t.rng(l,.3,.7),(.47,.38,.26),(.78,.70,.56));mat.fin(t,o,c,t.rng(l,.3,.7,.8,.95),t.bump(l,.6,.0002));PG=m
    put(rbox('cover_bottom',(W,H,.0026),CL,.0008,3),(0,0,.0013),parent=E);put(rbox('cover_top',(W,H,.0026),CL,.0008,3),(0,0,T-.0013),parent=E);put(rbox('page_block',(W-.0045,H-.008,T-.0054),PG,.0006,2),(-.0013,0,T/2),parent=E);a=np.linspace(-math.pi/2,math.pi/2,24);sp=np.stack([-W/2+.0012-.0030*np.cos(a),T/2+(T/2-.0013)*np.sin(a)],1);V=[];n=2
    for y in(-H/2+.0006,H/2-.0006): V+=[(x,y,z) for x,z in sp]
    s=mesh('spine',V,gridf(24,2),CL);s.parent=E;so=s.modifiers.new('s','SOLIDIFY');so.thickness=.0024;so.offset=0;b=s.modifiers.new('b','BEVEL');b.width=.0006;b.segments=2
    GF=mat.metal('foil',(.95,.72,.36),.34,dirt=.15);f=None
    try: f=bpy.data.fonts.load('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc')
    except Exception as e: print('FONT',e)
    for s_,sz,y in(('午后',.031,.040),('AFTERNOON',.0080,.013)):
        o=text(s_,sz,GF,.00006);o.parent=E;o.location=(0,y,T+.00020)
        if f: o.data.font=f
    u=np.linspace(0,1,30);RB=mat.plain('ribbon',(.42,.10,.06),.6);y=-H/2+.004-u*.034;V=[]
    for i in range(30): V+=[(.018+.004*math.sin(u[i]*4),y[i],max(.0006,(T/2)*(1-ss(.10,.75,u[i])))),(.0235+.004*math.sin(u[i]*4+.2),y[i],max(.0006,(T/2)*(1-ss(.12,.80,u[i]))))]
    r=mesh('ribbon',V,gridf(2,30),RB);r.parent=E;q=r.modifiers.new('s','SOLIDIFY');q.thickness=.0004
    # reading glasses lying on it
    F=bpy.data.objects.new('_specs',None);link(F);F.parent=E;F.location=(.006,-.046,T);F.rotation_euler=(0,0,D2R(-24));FR=mat.metal('gold_wire',(.80,.58,.32),.18,dirt=.12);LN=mat.clear('lens',(.98,.99,.985),1.52,.35,.95);th=np.linspace(0,2*math.pi,90)
    for sg in(-1,1):
        cx=sg*.0325;loop=np.stack([cx+.0228*np.cos(th),.0025*(np.abs(cx+.0228*np.cos(th))/.055)**2*0+0*th,.0222+.0212*np.sin(th)],1);tube('rim',loop[:-1].tolist()+[loop[0].tolist()],.00085,FR,12,cap=False).parent=F
        n=44;rr_,tt=np.meshgrid(np.linspace(0,1,10),th[:-1],indexing='ij');V=np.stack([cx+.0226*rr_*np.cos(tt),-.0018*(1-rr_**2),.0222+.0210*rr_*np.sin(tt)],-1).reshape(-1,3);l=mesh('lens',V,gridf(89,10,wrap=True),LN);l.parent=F;wd=l.modifiers.new('w','WELD');wd.merge_threshold=1e-6;q=l.modifiers.new('s','SOLIDIFY');q.thickness=.0013
        P=np.array([(sg*.0553,0,.0300),(sg*.0615,-.001,.0305),(sg*.0635,.004,.0302),(sg*.0630,.045,.0215),(sg*.0620,.085,.0125),(sg*.0600,.112,.0040),(sg*.0575,.128,.0014)]);from scipy.interpolate import CubicSpline;C=CubicSpline(np.arange(7),P)(np.linspace(0,6,90));tube('temple',C,np.r_[np.full(58,.0008),np.linspace(.0008,.0019,14),np.full(18,.0019)],FR,12).parent=F
        tube('pad_arm',[(sg*.0105,0,.0250),(sg*.0085,.004,.0235),(sg*.0080,.0065,.0200)],.0004,FR,8).parent=F
    b=np.linspace(0,math.pi,24);tube('bridge',np.stack([-.0102*np.cos(b),0*b,.0265+.0045*np.sin(b)],1),.0009,FR,12).parent=F
# ------------------------------------------------------------------ flowers
def flowers():
    E=(.022,.190);G=mat.clear('amber_glass',(.62,.28,.07),1.5,.3,.7);lathe('vase',[(1e-5,.001),(.0200,0,.002),(.0245,0,.003),(.0255,.006,.006),(.0255,.055,.012),(.0130,.074,.010),(.0125,.088,.002),(.0148,.0895,.0010),(.0148,.0930,.0010),(.0112,.0932,.0008),(.0104,.074,.010),(.0232,.054,.012),(.0232,.007,.005),(1e-5,.0055)],G,seg=160).location=(*E,0)
    m,t,o=mat.new('petal_white');co=t.obj();c=t.mix(t.rng(t.noise(t.scale(co,(300,20,1)),1.,4),.3,.7),(.74,.72,.64),(.88,.87,.82));p=mat.fin(t,o,c,t.rng(t.noise(co,200),.3,.7,.45,.6));mat.add_translucent(t,o,p,(.85,.84,.72),.35);PW=m
    m,t,o=mat.new('disc_yellow');co=t.obj();v=t.voro(co,900);mat.fin(t,o,t.mix(t.rng(v,.1,.6),(.72,.36,.015),(.36,.13,.005)),t.rng(v,0,.6,.6,.85),t.bump(v,.8,-.0005));DY=m;GR=mat.plain('stem_green',(.085,.135,.035),.55);rg=np.random.default_rng(3);PT=[]
    for k in range(5):
        a,b=np.meshgrid(np.linspace(0,1,12),np.linspace(-1,1,7));a,b=a.ravel(),b.ravel();w=.0021*np.sin(np.pi*np.clip(a,.02,1)**.62*.93)**.6;PT.append(mesh('petalp',np.stack([.0022+a*.0088,b*w,-.0022*a**2*rg.uniform(.3,1.6)+.0006*b**2+rg.uniform(-.0005,.0005)*np.sin(a*5)],1),gridf(12,7),PW,linked=False))
    pts=[];rot=[];scl=[]
    for i in range(9):
        an=i*2.4+rg.normal(0,.3);sp=rg.uniform(.012,.050);h=rg.uniform(.120,.172);tip=np.array([E[0]+sp*math.cos(an),E[1]+sp*math.sin(an),h]);b=np.array([E[0]-.006*math.cos(an),E[1]-.006*math.sin(an),.012]);n_=np.array([E[0]+.006*math.cos(an),E[1]+.006*math.sin(an),.090]);u=np.linspace(0,1,24)[:,None];C=(1-u)**2*b+2*u*(1-u)*n_+u**2*tip;tube('stalk',C,.00075,GR,8);d=tip-C[-3];d/=np.linalg.norm(d);d=d*.55+UP*.35+np.array([-.25,-.35,0])+rg.normal(0,.12,3);d/=np.linalg.norm(d);S=rg.uniform(.85,1.2);dk=lathe('disc',[(1e-5,-.0008),(.0030,-.0004,.0006),(.0036,.0008,.001),(.0024,.0026,.0012),(1e-5,.0032)],DY,seg=36);dk.location=tip;dk.rotation_euler=align([d])[0];dk.scale=(S,)*3
        M=Matrix.Identity(3);from mathutils import Euler;B=Euler(align([d])[0]).to_matrix();npt=rg.integers(13,18)
        for j in range(npt): pts.append(tip);rot.append(tuple((B@Matrix.Rotation(j*2*math.pi/npt+rg.normal(0,.05),3,'Z')@Matrix.Rotation(rg.normal(.12,.10),3,'Y')).to_euler()));scl.append((S*rg.uniform(.9,1.08),)*3)
        for j in range(5):
            q=C[rg.integers(13,21)];z=rg.uniform(0,6.28);tube('leaflet',[q,q+np.array([math.cos(z)*.006,math.sin(z)*.006,.004]),q+np.array([math.cos(z)*.013,math.sin(z)*.013,.005])],[.0005,.0004,.0001],GR,6)
    scatter('petals',np.array(pts),np.array(rot),np.array(scl),PT)
# ------------------------------------------------------------------ table and room
def plate(): lathe('plate',[(1e-5,.0035),(.050,.0035,.001),(.052,0,.0008),(.056,0,.001),(.058,.0035,.0015),(.078,.0075,.012),(.1010,.0190,.003),(.1016,.0212,.0010),(.0996,.0214,.0010),(.076,.0110,.012),(.066,.0088,.006),(1e-5,.0086)],glaze('plate_glaze',(.165,.205,.215),.25),seg=220).location=(.134,-.002,0)
def table():
    m,t,o=mat.new('marble');co=t.obj();w=t('VectorMath',{0:co,1:t('VectorMath',{0:t('TexNoise',{'Vector':co,'Scale':5.,'Detail':5.}).outputs[1],'Scale':.22},operation='SCALE').outputs[0]},operation='ADD').outputs[0];v=lambda sc,wd,q=w:t.rng(t.m('ABSOLUTE',t.m('SUBTRACT',t.noise(q,sc,4,.55,.6),.5)),0,wd,1,0);a=t.mul(v(3.1,.020),t.rng(t.noise(co,6,3),.38,.62));b=t.mul(v(8.5,.022),t.rng(t.noise(co,9,3),.45,.65));c=t.mix(t.rng(t.noise(w,3.2,7,.62),.3,.7),(.52,.505,.48),(.76,.745,.715));c=t.mix(t.mul(a,.70),c,(.20,.195,.19));c=t.mix(t.mul(b,.42),c,(.33,.29,.23));c=t.tone(c,.25,co,90,.85,1.1)
    sm=t.rng(t.noise(co,13,7,.7,.8),.35,.7);cr=t.rng(t.noise(t.scale(co,(3,60,1),(0,0,.7)),7,3,.6),.715,.735);mat.fin(t,o,c,t.m('ADD',t.rng(sm,0,1,.13,.27),t.mul(cr,.15)),t.bump(cr,.2,-.00006),**{'Specular IOR Level':.5});lathe('table_top',[(1e-5,-.024),(.418,-.024,.002),(.4215,-.020,.003),(.4215,-.004,.003),(.4180,0,.003),(1e-5,0)],m,seg=300).location=(0,.10,0);lathe('table_band',[(.4205,-.0225),(.4240,-.0225,.0006),(.4240,-.0050,.0006),(.4205,-.0050)],mat.metal('band_brass',(.66,.47,.22),.24),seg=300).location=(0,.10,0)
    SG=mat.plain('sugar',(.82,.78,.70),.7);rg=np.random.default_rng(9);g=rbox('_grain',(1,1,1),SG,.12,2);n=170;p=np.stack([rg.normal(.035,.020,n),rg.normal(-.142,.011,n),np.full(n,.0003)],1);s=rg.uniform(.00028,.0006,n);scatter('_sugar',p,rg.uniform(0,6,(n,3)),np.stack([s,s*rg.uniform(.7,1.2,n),s],1),[g])
def room():
    WD=mat.wood('room_floor',(.060,.030,.014),(.205,.115,.058),.45,axis=1,s=3.);put(rbox('room_floor',(9,9,.04),WD,.003,2),(0,2.2,-.76));m,t,o=mat.new('room_wall');co=t.obj();pn=t.m('PINGPONG',t.mul(t.xyz(co)[0],1.),.09);gr=t.rng(pn,.0,.006,1,0);c=t.tone(t.mix(0.,(.040,.072,.060),(0,0,0)),.4,co,3,.7,1.2);mat.fin(t,o,t.mix(gr,c,(.010,.018,.015)),t.rng(t.noise(co,6),.3,.7,.4,.6),t.bump(gr,.6,-.004));put(rbox('room_back',(9,.1,3.6),m,.003,2),(0,4.1,1.0))
    CW=mat.wood('room_chair',(.035,.016,.008),(.150,.070,.030),.40,axis=2,s=1.5);TW=mat.plain('room_top',(.60,.57,.52),.25);LG=mat.metal('room_leg',(.05,.05,.05),.4);rg=np.random.default_rng(4);CU=glaze('room_cup',(.70,.66,.58),.2)
    for x,y in((-.75,1.55),(.80,1.75),(.10,2.95),(-1.9,2.9),(1.9,3.0)):
        lathe('room_table',[(1e-5,-.03),(.33,-.03,.006),(.33,0,.006),(1e-5,0)],TW,seg=80).location=(x,y,-.01);tube('room_post',[(x,y,-.03),(x,y,-.74)],.028,LG,16);lathe('room_c',[(1e-5,0),(.03,0,.004),(.045,.06,.02),(.043,.06),(1e-5,.01)],CU,seg=40).location=(x+.08,y-.06,-.008)
        for q in(rg.uniform(.3,1.0),rg.uniform(3.4,4.2)):
            c,s=math.cos(q),math.sin(q);cx,cy=x+.50*c,y+.50*s;lathe('room_seat',[(1e-5,0),(.20,0,.012),(.20,.028,.012),(1e-5,.028)],CW,seg=60).location=(cx,cy,-.30);a=np.linspace(0,math.pi,40);px,py=cx+.17*c,cy+.17*s;tube('room_hoop',np.stack([px-s*.19*np.cos(a),py+c*.19*np.cos(a),-.28+.46*np.sin(a)**.6],1),.013,CW,14);tube('room_hoop2',np.stack([px-s*.12*np.cos(a),py+c*.12*np.cos(a),-.28+.34*np.sin(a)**.6],1),.009,CW,12)
            for k in(-1,1):
                for j in(-1,1): tube('room_l',[(cx+k*.13,cy+j*.13,-.30),(cx+k*.19,cy+j*.19,-.74)],.012,CW,10)
    m,t,o=mat.new('room_lamp');e=t('Emission',{0:(1,.60,.27,1),1:16.});t.l.new(e.outputs[0],o.inputs[0]);SH=lathe
    for x,y,z in((-.72,1.62,.10),(.88,1.80,.10),(.15,3.0,.10),(1.75,3.1,.10),(-.62,3.9,.16),(-.05,3.9,.24),(.62,3.9,.13),(1.28,3.9,.22),(-1.35,3.9,.20)): lathe('room_bulb',[(1e-5,-.022),(.018,-.012,.006),(.022,.004,.008),(1e-5,.026)],m,seg=30).location=(x,y,z)
    # window on the left: its bars and a plant outside throw the shadows across the table
    FR=mat.plain('room_frame',(.045,.040,.036),.5);X=-1.35
    for y in np.arange(-.9,4.2,.46): put(rbox('room_mull',(.05,.034,2.6),FR,.004,2),(X,y+.10,1.05))
    for z in(-.12,.34,.80,1.26,1.72): put(rbox('room_rail',(.05,5.6,.030),FR,.004,2),(X,1.6,z))
    m,t,o=mat.new('room_leafshade');p=mat.fin(t,o,t.mix(t.rand(),(.03,.07,.015),(.07,.13,.03)),t.rng(t.rand(),0,1,.4,.6));g=np.linspace(0,1,8);V=[];F=[]
    for i in range(8): w=.034*math.sin(math.pi*min(.98,g[i]+.02)**.8);V+=[(g[i]*.13,-w,-.02*g[i]**2),(g[i]*.13,w,-.02*g[i]**2)]
    LF=mesh('_shadeleaf',V,gridf(2,8),m);n=150;q=rg.normal(0,1,(n,3))*[.10,.34,.30]+[-1.95,.95,.98];s=rg.uniform(.6,1.4,n);scatter('_shade',q,rg.uniform(0,6.28,(n,3)),np.stack([s,s,s],1),[LF])
def light():
    def sky(t,x,y,z,d):
        out=t.mix(t.rng(z,-.12,.5),(1.05,.88,.64),(.70,.86,1.12));out=t.mix(t.rng(t.noise(d,5,4),.45,.60),out,(.32,.36,.22));ins=t.mix(t.rng(t.noise(d,2.4,4),.40,.62),(.075,.055,.040),(.26,.185,.125));return t.mix(t.rng(x,-.42,-.55),ins,out),1.
    rig.world(sky);rig.sun(-122,29,12.5,angle=.75,col=(1,.74,.46))
    for i in range(3): rig.area((-1.30,-.10+.75*i,.62),(0,.1,.05),(.62,1.1),6.5,(1,.95,.86))
    rig.area((.95,-.75,.75),(0,.05,.04),(.9,.7),2.4,(1,.80,.60));rig.area((.2,2.3,2.2),(.1,2.6,-.4),(3.2,2.2),48.,(1,.70,.42));rig.area((-1.2,2.6,.8),(.6,2.8,-.2),(1.6,1.4),30.,(1,.93,.82))
def build(): coffee();plate();croissant();iced();book();flowers();table();room();light()
