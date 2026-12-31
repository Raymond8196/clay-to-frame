"""hard-surface product: a worn black-paint rangefinder, generic, no brand"""
import math, numpy as np, bpy
from mathutils import Matrix, Vector
from kit.geo import *
from kit import mat, rig
SIZES={'body':(.138,.033,.0745)}
CAMS={'hero':dict(loc=(-.175,-.285,.150),target=(.012,-.010,.028),lens=50,fstop=9,focus=(.0,-.040,.038)),
      'macro':dict(loc=(-.085,-.150,.082),target=(.012,-.034,.037),lens=70,fstop=11,focus=(.004,-.050,.037)),
      'top':dict(loc=(-.10,-.115,.170),target=(.022,.0,.074),lens=75,fstop=10,focus=(.03,-.004,.078))}
CONTACT={'body_bottom':0.,'can':.0007}
MUST_SEE=('focus','glass1','speed_dial','can','strap')
DEVELOP=dict(ev=.25,bloom=.25)
def build():
    rng=np.random.default_rng(3);A=mat.attr if hasattr(mat,'attr') else None
    PA=mat.painted('black_paint',(.012,.012,.013),wear=1.9,r=.0015);PB=mat.painted('barrel_paint',(.011,.011,.012),under=(.58,.57,.55),rough=.38,wear=1.3,r=.0006)
    CH=mat.metal('satin_chrome',(.60,.59,.57),.27);BR=mat.metal('brass',(.70,.50,.22),.30);LE=mat.leather('leatherette');SL=mat.metal('polished',(.72,.71,.69),.12)
    BK=mat.plain('flat_black',(.010,.010,.011),.8);WH=mat.plain('paint_white',(.72,.70,.64),.55);RD=mat.plain('paint_red',(.55,.035,.02),.5);YE=mat.plain('paint_yellow',(.72,.48,.08),.5)
    def coated(n,th,ior=1.6):
        m,t,o=mat.new(n);co=t.obj();r=t.mul(t.rng(t.noise(co,140,7,.7,1.2),.56,.78),.06);p=mat.fin(t,o,(1,1,1),r,None,**{'Transmission Weight':1.,'IOR':ior});p.inputs['Thin Film Thickness'].default_value=th;p.inputs['Thin Film IOR'].default_value=1.38;return m
    G1,G2,WG=coated('coat_violet',330),coated('coat_amber',470),coated('window_glass',300,1.5)
    # ------- body
    def ob(w,d,r=None): r=r or d/2-1e-5;return outline([(-w/2,-d/2,r),(w/2,-d/2,r),(w/2,d/2,r),(-w/2,d/2,r)],14)
    B=[];put(extrude('body_bottom',ob(.138,.0325),.0058,PA,.0009,4));put(extrude('body_leather',ob(.1366,.0312),.052,LE,.0004),(0,0,.0056));put(extrude('body_top',ob(.138,.0325),.0140,PA,.0011,4),(0,0,.0565))
    put(extrude('body_seam1',ob(.1372,.0318),.0006,BK,0),(0,0,.0563));put(extrude('body_seam2',ob(.1372,.0318),.0006,BK,0),(0,0,.0055))
    put(extrude('body_hump',outline([(-.052,-.0150,.003),(.030,-.0150,.003),(.030,.0150,.003),(-.052,.0150,.003)],8),.0052,PA,.0013,4),(0,0,.0693))
    # ------- finder windows (front)
    def win(x,z,w,h,g,frame=PA,deep=.004):
        y=-.0163;f=extrude('win_frame',outline([(-w/2-.0012,-h/2-.0012,.0011),(w/2+.0012,-h/2-.0012,.0011),(w/2+.0012,h/2+.0012,.0011),(-w/2-.0012,h/2+.0012,.0011)],5),.0010,frame,.0003);put(f,(x,y,z),(90,0,0))
        put(extrude('win_well',outline([(-w/2,-h/2,.0006),(w/2,-h/2,.0006),(w/2,h/2,.0006),(-w/2,h/2,.0006)],4),.0003,BK,0),(x,y-.00095,z),(90,0,0));put(extrude('win_glass',outline([(-w/2,-h/2,.0006),(w/2,-h/2,.0006),(w/2,h/2,.0006),(-w/2,h/2,.0006)],4),.0005,g,.0001),(x,y-.0013,z),(90,0,0))
    win(-.041,.0662,.0125,.0080,WG);win(.0245,.0662,.0060,.0050,WG)
    m,t,o=mat.new('frosted');co=t.obj();rb=t.m('SINE',t.mul(t.xyz(co)[0],9000.));mat.fin(t,o,t.mix(t.rng(rb,-1,1),(.42,.43,.41),(.74,.75,.72)),t.rng(t.noise(co,200),.3,.7,.3,.5),t.bump(rb,.4,.0002));win(-.0125,.0662,.0170,.0072,m)
    # ------- lens, built along z then turned to face -y
    E=bpy.data.objects.new('lens',None);link(E);E.location=(.0065,-.0155,.0335);E.rotation_euler=(math.radians(90),0,math.radians(0))
    def L(n,P,m,**k): o=lathe(n,P,m,**k);o.parent=E;return o
    L('mount',[(0,0),(.0268,0),(.0268,.0026,.0005),(.0246,.0030,.0003),(.0246,.0034),(0,.0034)],SL,seg=160)
    L('barrel1',[(.020,.0032),(.0243,.0032,.0002),(.0243,.0088,.0004),(.0225,.0092,.0002),(.0225,.0096)],PB,seg=160)
    L('focus',[(.020,.0096),(.0253,.0096,.0004),(.0253,.0128,.0004),(.0246,.0130,.0002),(.0246,.0136,.0002),(.0257,.0138,.0005),(.0257,.0198,.0005),(.0232,.0204,.0004),(.0226,.0204)],PB,knurl=(.0138,.0198,66,.0007))
    L('barrel2',[(.018,.0204),(.0222,.0204,.0002),(.0222,.0246,.0003),(.0206,.0250,.0002),(.0206,.0252)],PB,seg=160)
    L('aperture',[(.018,.0252),(.0220,.0252,.0003),(.0220,.0278,.0002),(.0223,.0279,.0003),(.0223,.0312,.0004),(.0204,.0316,.0003)],PB,knurl=(.0279,.0312,84,.0005))
    L('front',[(.0205,.0314),(.0209,.0318,.0002),(.0209,.0372,.0005),(.0197,.0374,.0003)],PB,seg=160)
    th=[(.0197,.0374)]+[(.0197-(.00022 if i%2 else 0),.0370-i*.00022) for i in range(14)]+[(.0194,.0338,.0002),(.0168,.0333,.0004),(.0164,.0318,.0003),(.0146,.0314,.0002),(.0143,.0290)];L('filter_thread',th,PB,seg=160,seg_f=2)
    L('chrome_ring',[(.0150,.03150),(.0152,.03185,.0001),(.0142,.03185,.0001),(.0140,.0312)],SL,seg=160)
    cap=lambda r,R,z0,th_,s=1:[(1e-5,z0+s*(R-(R*R-0)**.5))]+[(r*u,z0-s*(R-(R*R-(r*u)**2)**.5)) for u in np.linspace(.08,1,16)]+[(r,z0-s*(R-(R*R-r*r)**.5)-th_),(1e-5,z0-s*(R-(R*R-r*r)**.5)-th_)]
    L('glass1',cap(.0143,.027,.0332,.0012),G1,seg=96,seg_f=1);L('glass2',cap(.0118,.021,.0262,.0010),G2,seg=96,seg_f=1);L('glass3',cap(.0090,.030,.0120,.0010),G1,seg=96,seg_f=1)
    L('tube_in',[(.0143,.0290),(.0132,.0275),(.0130,.0262),(.0122,.0258),(.0119,.0235),(.0105,.0228),(.0104,.0190)],BK,seg=96)
    for i in range(10): # iris
        a=i*2*math.pi/10;q=[(math.cos(a)*.0056,math.sin(a)*.0056),(math.cos(a+.63)*.0056,math.sin(a+.63)*.0056),(math.cos(a+1.0)*.0122,math.sin(a+1.0)*.0122),(math.cos(a+.1)*.0122,math.sin(a+.1)*.0122)];V=[(x,y,.0189+.00004*(j%2)+.00002*i) for j,(x,y) in enumerate(q)];o=mesh('_iris',V,[[0,1,2,3]],mat.plain('iris',(.03,.03,.034),.38) if i==0 else bpy.data.materials['iris'],False);o.parent=E
    L('_void',[(1e-5,.0060),(.0104,.0060),(.0104,.0190)],BK,seg=64)
    def onlens(O): 
        for o in O: o.parent=E
    onlens(ring_text(['∞' if 0 else 'inf','10','5','3','2','1.5','1.2','1'],.02533,.0021,WH,z=.0112,a0=110,step=26,flip=-1));onlens(ring_text(['16','11','8','5.6','4','2.8','2'],.02205,.0020,WH,z=.0265,a0=128,step=15,flip=-1))
    onlens(ring_text(['16','8','4','|','4','8','16'],.02435,.0019,WH,z=.0064,a0=126,step=12,flip=-1))
    o=lathe('red_dot',[(1e-5,0),(.0011,0),(.0009,.0005,.0003),(1e-5,.0006)],RD,seg=24);o.parent=E;o.matrix_local=Matrix.Rotation(math.radians(90),4,'Z')@Matrix.Translation((.0224,0,.0228))@Matrix.Rotation(math.radians(90),4,'Y')
    s=' f/2  50 mm   No. 204817   ';O=[]  # engraving around the front ring
    for i,ch in enumerate(s):
        if ch==' ': continue
        o=text(ch,.0021,WH);a=math.radians(200-i*8.4);o.matrix_world=Matrix.Rotation(a,4,'Z')@Matrix.Translation((.0181,0,.03365))@Matrix.Rotation(math.radians(-90),4,'Z');O.append(o)
    onlens(O)
    # focus tab
    o=extrude('tab',outline([(-.005,0,.001),(.005,0,.001),(.0032,.0075,.002),(-.0032,.0075,.002)],6),.0045,PB,.0006);o.parent=E;o.matrix_local=Matrix.Rotation(math.radians(-90),4,'Z')@Matrix.Translation((.0250,0,.0146))@Matrix.Rotation(math.radians(-90),4,'Z')
    # ------- top controls
    zt=.0705
    def dial(n,x,y,r,h,m,k,z=zt,**kw): return put(lathe(n,[(1e-5,0),(r,0),(r,h,.0005),(r-.0010,h+.0005,.0004),(r-.0013,h+.0003,.0002),(1e-5,h+.0003)],m,knurl=(.0004,h-.0002,k,.00035)),(x,y,z))
    dial('speed_dial',.0405,.0015,.0082,.0050,PA,54)
    for o in ring_text(['B','1','2','4','8','15','30','60','125','250','500'],.0052,.0020,WH,z=0,face='up',a0=60,flip=-1): o.location+=Vector((.0405,.0015,zt+.00533))
    put(lathe('speed_hub',[(1e-5,0),(.0024,0),(.0024,.0007,.0002),(1e-5,.0008)],CH,seg=48),(.0405,.0015,zt+.0053))
    put(lathe('index',[(1e-5,0),(.0007,0),(.0006,.0003,.0002),(1e-5,.0003)],WH,seg=20),(.0312,-.004,zt))
    put(lathe('adv_base',[(1e-5,0),(.0088,0),(.0088,.0018,.0004),(.0080,.0022,.0003),(1e-5,.0022)],PA,seg=96),(.0580,.0010,zt))
    put(lathe('release_collar',[(.0030,0),(.0048,0),(.0045,.0036,.0004),(.0036,.0038,.0003),(.0032,.0022)],CH,seg=64),(.0580,.0010,zt+.0040));put(lathe('release',[(1e-5,.0),(.0031,0),(.0031,.0030,.0006),(.0012,.0028,.0004),(.0010,.0018),(1e-5,.0018)],SL,seg=64),(.0580,.0010,zt+.0040))
    lv=outline([(-.0085,-.0060,.0059),(.0080,-.0080,.0060),(.0075,.0050,.004),(-.002,.0095,.004),(-.0085,.0060,.005)],8);put(extrude('adv_plate',lv,.0018,PA,.0005),(.0580,.0010,zt+.0022))
    a=np.linspace(-.2,1.15,16);R1=.0098+a*.0050;arm=np.concatenate([np.stack([np.cos(a)*R1,np.sin(a)*R1],1),np.stack([np.cos(a[::-1])*(R1[::-1]-.0042*(1-.35*np.clip(a[::-1],0,1))),np.sin(a[::-1])*(R1[::-1]-.0042*(1-.35*np.clip(a[::-1],0,1)))],1)]);put(extrude('adv_arm',arm,.0030,PA,.0006),(.0580,.0010,zt+.0016),(0,0,28))
    dial('rewind',-.0580,.0005,.0098,.0056,PA,60);put(lathe('rewind_post',[(1e-5,0),(.0030,0),(.0030,.0016,.0004),(1e-5,.0017)],CH,seg=48),(-.0580,.0005,zt+.0054));put(extrude('crank',outline([(-.0082,-.0016,.0015),(.0080,-.0022,.0020),(.0080,.0022,.0020),(-.0082,.0016,.0015)],6),.0011,SL,.0003),(-.0580,.0005,zt+.0064),(0,0,35));q=math.radians(35);put(lathe('crank_knob',[(1e-5,0),(.0021,0),(.0024,.0030,.0006),(1e-5,.0033)],PA,seg=48),(-.0580-.0068*math.cos(q),.0005-.0068*math.sin(q),zt+.0074))
    # accessory shoe
    zs=.0745;put(rbox('shoe_base',(.0205,.0185,.0010),CH,.0002),(-.011,.0015,zs+.0004))
    for s in(-1,1): put(rbox('shoe_wall',(.0012,.0180,.0026),CH,.0004),(-.011+s*.0099,.0015,zs+.0016));put(rbox('shoe_lip',(.0036,.0180,.0008),CH,.0003),(-.011+s*.0084,.0015,zs+.0028))
    for x,y in((-.016,-.004),(-.006,-.004),(-.016,.007),(-.006,.007)): put(lathe('screw',[(1e-5,0),(.0013,0),(.0011,.0004,.0002),(1e-5,.0005)],SL,seg=32),(x,y,zs+.0007));put(rbox('screw_slot',(.0024,.00035,.0002),BK,0),(x,y,zs+.00118),(0,0,rng.uniform(0,180)))
    # body screws, self timer, strap lugs
    for x,z in((-.055,.0610),(.0560,.0610),(-.0600,.0030),(.0600,.0030)):
        put(lathe('screw',[(1e-5,0),(.0013,0),(.0011,.0004,.0002),(1e-5,.0005)],SL,seg=32),(x,-.0162,z),(90,0,0));put(rbox('screw_slot',(.0024,.0002,.00035),BK,0),(x,-.0167,z),(0,rng.uniform(0,180),0))
    put(lathe('timer_hub',[(1e-5,0),(.0058,0),(.0058,.0016,.0004),(.0040,.0030,.0004),(1e-5,.0032)],CH,seg=80),(-.0385,-.0154,.0420),(90,0,0));put(extrude('timer_arm',outline([(-.0021,.001,.0015),(.0021,.001,.0015),(.0030,-.0170,.0028),(-.0030,-.0170,.0028)],7),.0018,PA,.0005),(-.0385,-.0175,.0420),(90,0,0))
    for s in(-1,1):
        put(lathe('lug',[(1e-5,0),(.0034,0),(.0034,.0012,.0004),(.0016,.0018,.0004),(.0016,.0034,.0003),(.0026,.0040,.0004),(1e-5,.0044)],CH,seg=48),(s*.0683,0,.0530),(0,s*90,0))
        a=np.linspace(0,2*math.pi*.97,50);tube('split_ring',np.stack([0*a+s*.0710,np.sin(a)*.0050,.0482+np.cos(a)*.0050],1)+np.stack([s*a*.00016,0*a,0*a],1),.00045,SL,10)
    # ------- strap
    LB=mat.leather('strap_leather',(.105,.045,.018),.62)
    def strap(K,n=260,w=.0095,th=.0019):
        K=np.array(K,float);from scipy.interpolate import CubicSpline;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K[:,:3],axis=0),axis=1))];C=CubicSpline(s,K);u=np.linspace(0,s[-1],n);q=C(u);P=q[:,:3];T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);tw=q[:,3];X=np.cross(T,UP);X/=np.linalg.norm(X,axis=1,keepdims=True);Y=np.cross(X,T);X2=X*np.cos(tw)[:,None]+Y*np.sin(tw)[:,None];Y2=np.cross(X2,T);sec=outline([(-w/2,-th/2,th*.45),(w/2,-th/2,th*.45),(w/2,th/2,th*.45),(-w/2,th/2,th*.45)],4);V=(P[:,None]+sec[None,:,:1]*X2[:,None]+sec[None,:,1:]*Y2[:,None]).reshape(-1,3);mesh('strap',V,gridf(len(sec),n,wrap=True),LB)
        st=np.arange(4,n-3);D=np.stack([P[st]+X2[st]*(w/2-.0012)*g+Y2[st]*(-th/2-.0001)*sgn for g in(-1,1) for sgn in(-1,1)],0).reshape(-1,3);TT=np.tile(T[st],(4,1));TH=mat.plain('thread',(.52,.42,.28),.8) if 'thread' not in bpy.data.materials else bpy.data.materials['thread']
        sg=lathe('stitch',[(1e-5,-.0008),(.00022,-.0006,.0002),(.00022,.0006,.0002),(1e-5,.0008)],TH,seg=8);n_=len(D);scatter('stitches',D,align(TT),np.ones((n_,3)),[sg])
    strap([(.0712,.0,.0432,1.45),(.078,.002,.030,1.2),(.092,.008,.0075,.35),(.112,.030,.0016,0),(.105,.075,.0016,0),(.050,.100,.0016,0),(-.02,.092,.0018,0),(-.075,.105,.0016,0),(-.135,.090,.0016,0),(-.150,.045,.0016,0),(-.118,.012,.0040,-.2),(-.083,.001,.026,-1.1),(-.0712,.0,.0432,-1.45)])
    # ------- film cassette
    FC=bpy.data.objects.new('cassette',None);link(FC);FC.location=(.083,-.066,.0131);FC.rotation_euler=(math.radians(90),0,math.radians(-22))
    m,t,o=mat.new('label');co=t.obj();z=t.xyz(co)[2];c=t.mix(t.rng(z,.0145,.0146),(.60,.36,.045),(.055,.055,.06));c=t.mix(t.mul(t.rng(z,.0118,.0119),t.rng(z,.0146,.0145)),c,(.66,.64,.58));c=t.tone(c,.4,co,90,.75,1.2);e=t.mul(t.rng(t.noise(co,260,7,.75),.62,.66),.9);mat.fin(t,o,t.mix(e,c,(.55,.54,.52)),t.rng(t.noise(co,120,6),.3,.7,.28,.45),t.bump(t.noise(co,90,5),.12,.0004),Metallic=t.mul(e,1.))
    for n,P,mm in(('can',[(.0124,-.0175),(.0124,.0175)],m),('cap1',[(1e-5,.0186),(.0080,.0186),(.0084,.0180),(.0116,.0182,.0003),(.0130,.0190,.0005),(.0130,.0172,.0003),(.0124,.0170)],BK),('cap2',[(1e-5,-.0186),(.0080,-.0186),(.0084,-.0180),(.0116,-.0182,.0003),(.0130,-.0190,.0005),(.0130,-.0172,.0003),(.0124,-.0170)],BK),('spool',[(.0030,.0180),(.0058,.0180),(.0058,.0232,.0006),(.0040,.0232,.0004),(.0038,.0190)],BK)): o=lathe(n,P,mm,seg=96);o.parent=FC
    for tx,sz,an,z0,mm in(('135-36',.0070,112,-.005,BK),('ISO 400',.0036,140,-.0085,BK),('36 EXP.',.0026,155,-.0085,BK)):
        o=text(tx,sz,mm);a=math.radians(an);X=Vector((0,0,1));Z=Vector((math.cos(a),math.sin(a),0));Y=Z.cross(X);M=Matrix((X,Y,Z)).transposed().to_4x4();M.translation=Z*.01262+Vector((0,0,z0+.0));o.parent=FC;o.matrix_local=M
    m,t,o=mat.new('film');co=t.obj();mat.fin(t,o,t.tone(t.mix(0.,(.075,.030,.022),(0,0,0)),.4,co,60,.7,1.3),t.rng(t.noise(co,100,5),.3,.7,.12,.28),None,**{'Coat Weight':.4})
    # leader with punched sprocket holes: strip built from cells
    W_=.0349;xs=[];pitch=.00475;V=[];F=[];n=17
    def bend(x): 
        return np.array([.0015+x,-.01285+.0075*(x/.08)**2.2])
    ys=[-W_/2,-.01555,-.0127,.0127,.01555,W_/2]
    for i in range(n):
        for a,b,hole in((0,.35,0),(.35,.77,1),(.77,1,0)):
            for j in range(5):
                if hole and j in(1,3): continue
                p0,p1=bend((i+a)*pitch),bend((i+b)*pitch);k=len(V);V+=[(p0[0],p0[1],ys[j]),(p1[0],p1[1],ys[j]),(p1[0],p1[1],ys[j+1]),(p0[0],p0[1],ys[j+1])];F.append([k,k+1,k+2,k+3])
    o=mesh('leader',V,F,m,True);o.parent=FC;s=o.modifiers.new('s','SOLIDIFY');s.thickness=.00014
    # ------- table of boards
    WD=mat.wood('table',(.050,.024,.011),(.205,.105,.048),.40,axis=0,s=1.,plank='board')
    y=-.55;i=0
    while y<1.2:
        w=.118+.02*math.sin(i*2.3);o=rbox('board',(2.4,w-.0012,.03),WD,.0016,3);put(o,(.1*math.sin(i*5.1),y+w/2,-.0151+.0002*math.sin(i*3.)));o.data.attributes.new('board','FLOAT','POINT').data.foreach_set('value',np.full(len(o.data.vertices),(i*.618)%1,np.float32));y+=w;i+=1
    # dust and crumbs on the table
    p=np.stack([rng.uniform(-.3,.3,900),rng.uniform(-.25,.3,900),np.full(900,.0002)],1);s=rng.uniform(.00003,.00015,900);sp=lathe('_speck',[(1e-5,-1),(.8,-.6),(1,0),(.7,.7),(1e-5,1)],mat.plain('dust',(.30,.27,.23),.9),seg=7);scatter('_dust',p,rng.uniform(0,6,(900,3)),np.stack([s,s*rng.uniform(.4,1,900),s*.6],1),[sp])
    light()
def light():
    rig.room(s=.35)
    for i in range(2):
        for j in range(3): rig.area((-.62+.10*i,.52-.42*i+.0,.38+.30*j),(0,0,.03),(.37,.26),9.,(.80,.90,1.))   # six window panes
    rig.area((.9,-.35,.55),(0,0,.04),(.5,.5),1.6,(1,.72,.46));rig.area((.15,-1.1,.9),(0,0,.03),(.9,.25),1.5,(.9,.95,1))
