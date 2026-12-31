"""a rainy afternoon by the cafe window: drops on the glass, wet street outside, one candle inside"""
import math, numpy as np, bpy
from mathutils import Matrix, Vector
from scipy.spatial import cKDTree
from kit.geo import *
from kit import mat, rig
from scenes import cafe as C
ASPECT=3/2;BOUNCES=12
WY=.235                                   # the pane
CAMS={'hero':dict(loc=(.020,-.640,.235),target=(.012,.05,.112),lens=45,fstop=6.3,focus=(-.03,.060,.06)),
      'drops':dict(loc=(-.02,-.20,.20),target=(.02,WY,.185),lens=60,fstop=5.6,focus=(.02,WY,.185)),
      'cup':dict(loc=(-.13,-.37,.190),target=(-.068,-.03,.062),lens=58,fstop=6.3,focus=(-.07,-.055,.058))}
CAMS['book']=dict(loc=(.10,-.27,.23),target=(.158,.01,.02),lens=60,fstop=8.)
CONTACT={'saucer':0.,'cover_bottom':0.,'candle_cup':0.}
MUST_SEE=('cup','latte','cover_top','candle_cup','spoon')
CLAY_HIDE=('window_pane','_rain','_steam','_film')
LINT_IGNORE=('_','out_','window_pane')
DEVELOP=dict(ev=.12,bloom=.55,thr=.85)
D2R=math.radians
def rain():
    rg=np.random.default_rng(21);X0,X1,Z0,Z1=-.62,.66,.020,.62;W=mat.clear('rain_water',(1,1,1),1.333,0.,.98)
    def drop(k,kind):
        """closed water lens; local +x points down the pane, +z away from it"""
        r_=np.random.default_rng(100*kind+k);n,m=44,14;u,v=np.meshgrid(np.linspace(0,2*math.pi,n,endpoint=False),np.linspace(0,1,m));rad=np.sin(v*math.pi/2)**.82;h=np.cos(v*math.pi/2)*(.62,.50,.40)[kind];w=1+(.03,.10,.13)[kind]*np.sin(2*u+r_.uniform(0,6))+(.02,.06,.08)[kind]*np.sin(3*u+r_.uniform(0,6));x,y=rad*np.cos(u)*w,rad*np.sin(u)*w
        if kind==2: x=x*1.32;y=y*(1+.20*x);h=h*(1+.28*x)             # heavy drops sag
        V=np.stack([x,y,h],-1).reshape(-1,3);b=V[-n:].copy();q=np.concatenate([b*[.5,.5,1],b*[.001,.001,1]]);F=np.concatenate([gridf(n,m,wrap=True),gridf(n,3,n*(m-1),wrap=True)]);return mesh('_rainp',np.concatenate([V,q]),F,W)
    P=[[drop(k,j) for k in range(5)] for j in range(3)]
    # runs: a heavy drop slides, sweeps the small ones away and leaves beads behind
    runs=[];beads=[];heads=[]
    for i in range(46):
        x=rg.uniform(X0,X1);zt=rg.uniform(.30,Z1);ze=rg.uniform(.05,zt-.10);z=np.arange(zt,ze,-.0025);x=x+np.cumsum(rg.normal(0,.00038,len(z)))+.0022*np.sin(z*rg.uniform(18,46)+i);runs.append(np.stack([x,z],1));heads.append((x[-1],z[-1],rg.uniform(.0030,.0046)));s=0
        while s<len(z)-10: beads.append((x[s]+rg.normal(0,.0005),z[s],rg.uniform(.0005,.0014)));s+=int(rg.uniform(2,8))
    n=16000;c=np.concatenate([np.array(heads),np.array(beads),np.stack([rg.uniform(X0,X1,230),rg.uniform(Z0,Z1,230),rg.uniform(.0026,.0044,230)],1),np.stack([rg.uniform(X0,X1,2600),rg.uniform(Z0,Z1,2600),rg.uniform(.0011,.0025,2600)],1),np.stack([rg.uniform(X0,X1,n),rg.uniform(Z0,Z1,n),np.exp(rg.normal(-7.55,.38,n)).clip(.0002,.0012)],1)]);nf=len(heads)+len(beads);R=cKDTree(np.concatenate(runs));d,_=R.query(c[:,:2]);keep=(np.arange(len(c))<nf)|(d>.0034+c[:,2]*.6);c=c[keep];T=cKDTree(c[:,:2]);ok=np.ones(len(c),bool)
    for i in range(len(c)):                                    # bigger ones were listed first: they swallow what they touch
        if ok[i]:
            for j in T.query_ball_point(c[i,:2],c[i,2]*1.25+.0012):
                if j>i and np.hypot(*(c[j,:2]-c[i,:2]))<(c[i,2]+c[j,2])*1.06: ok[j]=False
    c=c[ok];kind=np.where(c[:,2]>.0025,2,np.where(c[:,2]>.0011,1,0));e0=align([[0,1,0]])[0]
    for k in range(3): q=c[kind==k];m=len(q);s=q[:,2];scatter(f'_rain{k}',np.stack([q[:,0],np.full(m,WY+.0002),q[:,1]],1),np.tile(e0,(m,1)),np.stack([s*(rg.uniform(1,1.25,m) if k else 1),s,s],1),P[k],k)
    for i,q in enumerate(runs):                                # the wet film just above each running drop
        q=q[-int(rg.uniform(10,34)):];L=len(q);u=np.linspace(0,1,L);a=np.linspace(0,math.pi,9);w=heads[i][2]*(.10+.62*u**1.5);V=np.stack([q[:,0][:,None]+w[:,None]*np.cos(a),WY+.0002+w[:,None]*.34*np.sin(a),np.repeat(q[:,1][:,None],9,1)],-1).reshape(-1,3);o=mesh('_film',V,gridf(9,L),W)
    print('DROPS',len(c),'runs',len(runs))
def window():
    m,t,o=mat.new('pane');co=t.pos();x=t.xyz(co);fr=t('Fresnel',{'IOR':1.5}).outputs[0];tr=t('BsdfTransparent',{0:(.97,.985,.98,1)});gl=t('BsdfGlossy',{0:(1,1,1,1),1:.0});a=t('MixShader',{0:fr,1:tr.outputs[0],2:gl.outputs[0]})
    # breath of condensation low down and in the corners
    f=t.m('ADD',t.rng(x[2],.02,.17,.75,0),t.rng(x[0],.24,.55,0,.35));f=t.mul(t.rng(t.m('ADD',f,t.rng(t.noise(co,7,6,.6),.3,.7,-.35,.25)),.0,.9),.42);d=t('BsdfTranslucent',{0:(.80,.84,.86,1)});b=t('MixShader',{0:f,1:a.outputs[0],2:d.outputs[0]});lp=t('LightPath').outputs['Is Shadow Ray'];t.l.new(t('MixShader',{0:lp,1:b.outputs[0],2:tr.outputs[0]}).outputs[0],o.inputs[0]);mesh('window_pane',[[-.8,WY,.0],[.8,WY,.0],[.8,WY,.8],[-.8,WY,.8]],[[0,1,2,3]],m)
    FR=mat.painted('window_paint',(.030,.038,.036),under=(.24,.15,.08),rough=.42,wear=1.1,r=.002,s=2.2);SL=mat.painted('sill_paint',(.030,.038,.036),under=(.24,.15,.08),rough=.45,wear=1.2,r=.003,s=2.2)
    put(rbox('window_mull',(.030,.040,.9),FR,.004,4),(-.262,WY,.42));put(rbox('window_rail',(1.7,.046,.030),FR,.005,4),(0,WY,.010));put(rbox('window_bead',(1.7,.012,.010),FR,.004,3),(0,WY-.026,.027));put(rbox('window_right',(.05,.05,.9),FR,.004,4),(.70,WY,.42));put(rbox('window_left',(.05,.05,.9),FR,.004,4),(-.78,WY,.42));put(rbox('window_sill',(1.7,.030,.016),SL,.005,4),(0,WY-.043,.004))
def counter():
    W=mat.wood('walnut',(.028,.013,.007),(.150,.075,.036),.30,axis=0,s=1.,wear=.6,plank='board')
    for i,(y,w) in enumerate(((-.40,.17),(-.225,.17),(-.055,.16),(.105,.15))):
        o=rbox('counter',(1.9,w-.0008,.034),W,.0022,4);put(o,(.05*i,y,-.0171));o.data.attributes.new('board','FLOAT','POINT').data.foreach_set('value',np.full(len(o.data.vertices),(.31+i*.618)%1,np.float32))
def candle():
    E=(-.205,.100);G=mat.clear('candle_glass',(.80,.42,.14),1.5,.3,.8);o=lathe('candle_cup',[(1e-5,.001),(.026,0,.002),(.031,0,.004),(.0335,.010,.01),(.0345,.062,.0008),(.0335,.0628,.0006),(.0322,.061,.001),(.0310,.010,.006),(1e-5,.0075)],G,seg=140);o.location=(*E,0)
    m,t,O=mat.new('wax');co=t.obj();r=t('VectorMath',{0:t.scale(co,(1,1,0))},operation='LENGTH').outputs['Value'];p=mat.fin(t,O,t.mix(t.rng(r,0,.022),(.95,.74,.46),(.80,.62,.42)),t.rng(t.noise(co,90),.3,.7,.25,.5),t.bump(t.noise(co,60,4),.15,.0008),**{'Subsurface Weight':1.,'Subsurface Scale':.012});p.inputs['Emission Color'].default_value=(1,.42,.10,1);t.l.new(t.rng(r,.002,.026,1.3,0),p.inputs['Emission Strength']);lathe('wax',[(1e-5,.008),(.0312,.008),(.0322,.040),(.0300,.0388,.002),(.0120,.0372,.004),(1e-5,.0370)],m,seg=100).location=(*E,0)
    tube('wick',[(E[0],E[1],.036),(E[0]+.0004,E[1],.043),(E[0]+.0016,E[1],.0475)],.0007,mat.plain('wick_black',(.02,.014,.01),.9),8)
    m,t,O=mat.new('flame');z=t.xyz(t.obj())[2];fa=t('LayerWeight',{0:.35}).outputs['Facing'];c=t.mix(t.rng(z,.0,.007),(.10,.22,1.),(1,.50,.13));c=t.mix(t.rng(z,.006,.016),c,(1,.70,.30));e=t('Emission',{0:c,1:t.mul(t.rng(z,.0,.009,1.5,26.),t.rng(fa,.0,.85,1.,.1))});tr=t('BsdfTransparent');t.l.new(t('MixShader',{0:t.m('MAXIMUM',t.rng(fa,.2,1.,0,.9),t.rng(z,.004,.0,0,.6)),1:e.outputs[0],2:tr.outputs[0]}).outputs[0],O.inputs[0]);f=lathe('_flame',[(1e-5,0),(.0022,.0015,.001),(.0040,.0065,.004),(.0030,.0135,.006),(.0010,.0205,.004),(1e-5,.0240)],m,seg=40,seg_f=8);f.location=(E[0]+.0012,E[1],.0445);f.visible_shadow=False
    l=bpy.data.lights.new('candle','POINT');l.energy=.55;l.color=(1,.50,.18);l.shadow_soft_size=.006;q=bpy.data.objects.new('candle',l);link(q);q.location=(E[0],E[1],.060)
def steam():
    m,t,o=mat.new('steam');co=t.obj();x=t.xyz(co);q=t.scale(co,(1,1,.34));w=t('VectorMath',{0:q,1:t('VectorMath',{0:t('TexNoise',{'Vector':q,'Scale':20.,'Detail':2.}).outputs[1],'Scale':.055},operation='SCALE').outputs[0]},operation='ADD').outputs[0];n=t.rng(t.noise(w,34,4,.55,.5),.50,.70);cx=t.m('SUBTRACT',x[0],t.mul(t.m('SINE',t.mul(x[2],31.)),.013));r=t.m('SQRT',t.m('ADD',t.mul(cx,cx),t.mul(x[1],x[1])));wd=t.rng(x[2],0,.20,.040,.034);d=t.mul(n,t.rng(t.m('DIVIDE',r,wd),.25,1.,1,0),t.rng(x[2],.0,.012),t.rng(x[2],.05,.185,1,0),34.);v=t('VolumeScatter',{0:(1,1,1,1),1:d,2:.35});t.l.new(v.outputs[0],o.inputs[1]);put(rbox('_steam',(.13,.13,.20),m,0),(0,0,0));b=bpy.data.objects['_steam'];V=coords(b);V[:,2]+=.10;set_coords(b,V);b.location=(-.072,-.055,.0585)
def street():
    """seen only through wet glass and out of focus: silhouettes, lights and reflections are enough"""
    rg=np.random.default_rng(5);G=-1.05;m,t,o=mat.new('out_asphalt');co=t.pos();pud=t.rng(t.noise(t.scale(co,(.5,1.2,1)),.9,5,.6),.42,.58);mat.fin(t,o,t.mix(pud,(.045,.048,.052),(.016,.018,.021)),t.mix(pud,(.30,)*3,(.05,)*3),t.bump(t.noise(co,24,6,.7),.35,.02));mesh('out_road',[[-60,.6,G],[60,.6,G],[60,90,G],[-60,90,G]],[[0,1,2,3]],m)
    PV=mat.plain('out_paving',(.13,.135,.14),.28);put(rbox('out_kerb',(120,3.2,.15),PV,.02),(0,12.8,G+.07));put(rbox('out_kerb2',(120,2.2,.15),PV,.02),(0,1.7,G+.03))
    def emit(n,c,s,shop=False):
        m,t,o=mat.new(n);q=(*c,1);k=s
        if shop:                                  # a lit interior: shelves, goods, darker corners, lamps up high
            p=t.pos();x=t.xyz(p);g=t.voro(t.scale(p,(2.6,.1,3.4)),1.,'F1',1);b=t('SeparateColor',{0:g}).outputs[0];sh=t.rng(t.m('PINGPONG',x[2],.31),.0,.05,.15,1.);q=t.mix(t.rng(b,.15,.9),tuple(v*.10 for v in c),t.mix(t.noise(p,1.7,3),c,(c[0],c[1]*.72,c[2]*.55)));q=t.mix(t.rng(t.noise(p,.55,3),.35,.62),tuple(v*.07 for v in c),q);k=t.mul(sh,t.rng(x[2],G+.3,G+2.4,.45,1.5),s)
        t.l.new(t('Emission',{0:q,1:k}).outputs[0],o.inputs[0]);return m
    WM=[emit('out_warm',(1,.58,.25),4.6,True),emit('out_warm2',(1,.72,.42),3.4,True),emit('out_cool',(.60,.80,1.),1.7,True),emit('out_dim',(1,.50,.20),.9)];x=-26
    while x<28:                                              # facades with shops below and scattered lit rooms above
        w=rg.uniform(4.5,8);h=rg.uniform(9,17);k=rg.uniform(.05,.13);F=mat.plain(f'out_wall{x:.0f}',tuple(k*np.array([1.05,.98,.92]) if rg.random()<.6 else k*np.array([1.2,.75,.6])),.7,s=20.);put(rbox('out_house',(w-.05,6,h),F,.03),(x+w/2,17.4,G+h/2));n=int(w/1.6)
        for f in range(int((h-4)/2.9)):
            for j in range(n):
                lit=rg.random();mt=WM[int(rg.integers(0,4))] if lit<.27 else mat.plain('out_pane',(.03,.035,.04),.08) if 'out_pane' not in bpy.data.materials else bpy.data.materials['out_pane'];put(rbox('out_win',(.85,.06,1.5),mt,0),(x+(j+.5)*w/n,14.38,G+4.7+f*2.9))
        s=WM[int(rg.integers(0,2))] if rg.random()<.72 else WM[2];put(rbox('out_shop',(w*.78,.08,2.1),s,0),(x+w/2,14.36,G+1.45));AW=mat.plain(f'out_awn{x:.0f}',[(.20,.035,.03),(.03,.09,.07),(.05,.06,.10)][int(rg.integers(0,3))],.6);put(rbox('out_awning',(w*.86,1.1,.08),AW,.02),(x+w/2,13.9,G+2.85),(18,0,0))
        for j in range(3): put(rbox('out_post',(.09,.12,2.2),F,0),(x+w*(.11+.39*j),14.30,G+1.45))
        x+=w
    PO=mat.plain('out_iron',(.02,.022,.024),.4);LB=emit('out_bulb',(1,.62,.28),38.);BL=mesh('out_ball',(sphere_points(1),)[0],[[0,0,0,0]],None) if 0 else None
    for x in(-9.5,-2.9,4.6,12.4): tube('out_lamp',[(x,11.6,G),(x,11.6,G+4.1)],.05,PO,10);lathe('out_globe',[(1e-5,-.17),(.12,-.12,.05),(.17,0,.1),(.12,.12,.05),(1e-5,.17)],LB,seg=24).location=(x,11.6,G+4.25)
    HL,TL=emit('out_head',(1,.93,.80),70.),emit('out_tail',(1,.05,.02),22.);CB=[mat.plain(f'out_car{i}',c,.18) for i,c in enumerate(((.05,.055,.065),(.16,.03,.025),(.22,.23,.24)))];GLS=mat.plain('out_carglass',(.015,.018,.02),.06)
    for i,(x,y,dr) in enumerate(((-5.2,6.9,1),(4.3,8.4,-1),(9.3,8.8,1),(-11.5,6.3,-1))):
        c=CB[i%3];put(rbox('out_body',(4.1,1.7,.62),c,.16,5),(x,y,G+.62));put(rbox('out_cabin',(2.2,1.5,.56),GLS,.22,5),(x-.2*dr,y,G+1.16));put(rbox('out_roof',(1.7,1.4,.07),c,.03,3),(x-.2*dr,y,G+1.45))
        for s in(-1,1):
            for f,mt in((1,HL),(-1,TL)): put(lathe('out_light',[(1e-5,-.03),(.085,-.03,.02),(.085,.03,.02),(1e-5,.04)],mt,seg=24),(x+dr*f*2.05,y+s*.62,G+.72),(0,90,0))
            put(lathe('out_side',[(1e-5,-.02),(.055,-.02,.01),(.055,.02,.01),(1e-5,.03)],HL if s*dr>0 else TL,seg=20),(x+s*1.93,y-.86,G+.72),(90,0,0))
        for s in(-1.25,1.25): put(lathe('out_wheel',[(1e-5,-.1),(.32,-.1,.04),(.32,.1,.04),(1e-5,.1)],PO,seg=30),(x+s,y-.78,G+.32),(90,0,0))
    CT=[mat.plain(f'out_coat{i}',c,.8) for i,c in enumerate(((.05,.045,.04),(.14,.10,.06),(.03,.045,.07)))];UM=[mat.plain(f'out_umb{i}',c,.35) for i,c in enumerate(((.36,.035,.025),(.02,.022,.025),(.42,.27,.05)))]
    for i,(x,y,ln) in enumerate(((2.05,12.5,1),(-6.4,12.6,-1),(-1.55,12.9,1),(-1.05,12.95,1))):     # people hurrying past: coat, legs mid-stride, a tilted umbrella
        H=(1.,.96,1.03,.92)[i];o=lathe('out_coat',[(1e-5,.52),(.19,.52,.02),(.165,.95,.1),(.20,1.34,.07),(.075,1.46,.03),(1e-5,1.47)],CT[i%3],seg=30);put(o,(x,y,G+.12),(0,3*ln,0),(1.*H,.68*H,H));lathe('out_headp',[(1e-5,-.12),(.075,-.07,.05),(.088,.02,.06),(.05,.11,.05),(1e-5,.125)],CT[(i+1)%3],seg=20).location=(x+.05*ln,y,G+.12+1.58*H)
        for sg in(-1,1): tube('out_leg',[(x+.02*sg,y,G+.70*H),(x+.13*sg*ln,y,G+.42),(x+(.24 if sg*ln>0 else -.27),y,G+(.13 if sg*ln>0 else .20))],[.085,.062,.045],CT[i%3],10)
        u=np.linspace(0,1,14);P=[(max(1e-5,.54*a),.23*(1-a**2.1)) for a in u];put(lathe('out_umbrella',P,UM[i%3],seg=40,seg_f=1),(x+.12*ln,y,G+1.90*H),(8,14*ln,20*i));tube('out_stick',[(x+.09*ln,y,G+1.15),(x+.14*ln,y,G+2.05)],.011,PO,6)
    SB=[emit(f'out_dot{i}',c,q) for i,(c,q) in enumerate((((1,.62,.26),26.),((1,.10,.05),20.),((.25,1.,.55),14.),((.75,.88,1.),20.)))]   # small lights near and far: signs, bikes, a string of bulbs
    for i in range(34): u=i/33;lathe('out_bulbs',[(1e-5,-.035),(.035,0,.02),(1e-5,.035)],SB[0],seg=12).location=(-7+13.5*u,13.3,G+3.45-.42*math.sin(math.pi*((u*4)%1)))
    for i in range(26): lathe('out_dots',[(1e-5,-.05),(.05,0,.03),(1e-5,.05)],SB[int(rg.choice([0,0,1,2,3]))],seg=12).location=(rg.uniform(-9,9),rg.uniform(9.5,13.5),G+rg.uniform(.6,3.2))
    # rain in the air
    m,t,o=mat.new('out_streak');tr=t('BsdfTransparent');tl=t('BsdfTranslucent',{0:(.9,.95,1,1)});t.l.new(t('MixShader',{0:.15,1:tr.outputs[0],2:tl.outputs[0]}).outputs[0],o.inputs[0]);s=mesh('_streakp',[[-.0009,0,0],[.0009,0,0],[.0188,0,.36],[.0170,0,.36]],[[0,1,2,3]],m);n=3600;y=rg.uniform(1.,11,n);p=np.stack([rg.uniform(-1,1,n)*(.8+y*.62),y,rg.uniform(G,3.2,n)],1);scatter('_streaks',p,np.zeros((n,3)),np.ones((n,3))*rg.uniform(.5,1.2,(n,1)),[s])
def light():
    def sky(t,x,y,z,d):
        c=t.mix(t.rng(z,-.02,.75),(.40,.47,.54),(.20,.25,.32));c=t.tone(c,.5,t.scale(d,(1,1,2.6)),2.2,.72,1.28);ins=t.mix(t.rng(t.noise(d,2.4,4),.40,.62),(.018,.013,.010),(.095,.062,.038));return t.mix(t.rng(y,-.10,.12),ins,c),1.
    rig.world(sky);a=rig.area((.05,1.05,1.05),(0,-.05,.0),(1.7,1.0),15.,(.72,.85,1.),visible=False);rig.area((-1.05,-.75,.70),(-.02,-.02,.03),(.45,.45),6.4,(1,.68,.40));rig.area((.9,-.9,.6),(.1,0,.05),(.8,.6),1.0,(1,.78,.56))
    m,t,o=mat.new('_lampglow');t.l.new(t('Emission',{0:(1,.60,.27,1),1:12.}).outputs[0],o.inputs[0])   # lamps behind the viewer, seen only as reflections in the pane
    for x,y,z in((-.62,-1.25,.62),(.36,-1.75,.78),(1.05,-1.5,.60)): lathe('_lampback',[(1e-5,-.05),(.045,-.03,.02),(.05,.01,.02),(1e-5,.055)],m,seg=30).location=(x,y,z)
def build():
    counter();C.coffee();bpy.data.objects['_cupset'].location=(-.072,-.055,0);bpy.data.objects['_cupset'].rotation_euler=(0,0,D2R(8));C.book();b=bpy.data.objects['_book'];b.location=(.158,.000,0);b.rotation_euler=(0,0,D2R(-15));candle();window();rain();steam();street();light()
