"""procedural materials. Rule: colour, roughness and height always vary, at three scales at least."""
import bpy, math
class NT:
    def __init__(s,nt): s.t=nt;s.n=nt.nodes;s.l=nt.links
    def __call__(s,ty,ins=None,**kw):
        n=s.n.new('ShaderNode'+ty)
        for k,v in kw.items(): setattr(n,k,v)
        for k,v in (ins or {}).items():
            i=n.inputs[k]
            if isinstance(v,bpy.types.NodeSocket): s.l.new(v,i)
            else: i.default_value=v
        return n
    def obj(s): return s('TexCoord').outputs['Object']
    def pos(s): return s('NewGeometry').outputs['Position']
    def nz(s): return s('SeparateXYZ',{0:s('NewGeometry').outputs['Normal']}).outputs[2]
    def xyz(s,co): return s('SeparateXYZ',{0:co}).outputs
    def attr(s,n): return s('Attribute',attribute_name=n).outputs['Fac']
    def rand(s): return s('ObjectInfo').outputs['Random']
    def noise(s,co,sc,det=5,ro=.55,dist=0): return s('TexNoise',{'Vector':co,'Scale':sc,'Detail':det,'Roughness':ro,'Distortion':dist}).outputs[0]
    def voro(s,co,sc,feature='F1',out=0,rnd=1.): return s('TexVoronoi',{'Vector':co,'Scale':sc,'Randomness':rnd},feature=feature).outputs[out]
    def rng(s,x,a,b,c=0.,d=1.): return s('MapRange',{0:x,1:a,2:b,3:c,4:d}).outputs[0]
    def m(s,op,a,b=0.,c=0.): return s('Math',{0:a,1:b,2:c},operation=op).outputs[0]
    def mul(s,*a):
        o=a[0]
        for b in a[1:]: o=s.m('MULTIPLY',o,b)
        return o
    def mix(s,f,a,b,mode='MIX'):
        n=s('Mix',data_type='RGBA',blend_type=mode);I=[i for i in n.inputs if i.enabled]
        for i,v in zip(I,(f,a,b)):
            if isinstance(v,bpy.types.NodeSocket): s.l.new(v,i)
            else: i.default_value=v if i.type=='VALUE' else (*v,1)[:4]
        return [o for o in n.outputs if o.enabled][0]
    def tone(s,c,amt,co,sc,lo=.5,hi=1.5,det=6): return s.mix(amt,c,s.mix(s.rng(s.noise(co,sc,det,.65),.3,.7),(lo,)*3,(hi,)*3),'MULTIPLY')
    def scale(s,co,v,rot=(0,0,0)): return s('Mapping',{'Vector':co,'Scale':v,'Rotation':rot}).outputs[0]
    def bump(s,h,st,d,nrm=None): return s('Bump',{'Height':h,'Strength':st,'Distance':d,**({'Normal':nrm} if nrm else {})}).outputs[0]
    def edge(s,r,lo=.02,hi=.25,co=None,sc=60.):
        """1 on convex-ish edges: where wear happens first"""
        b=s('Bevel',{'Radius':r},samples=6).outputs[0];d=s('VectorMath',{0:b,1:s('NewGeometry').outputs['Normal']},operation='DOT_PRODUCT').outputs['Value'];e=s.m('SUBTRACT',1.,d)
        if co is not None: e=s.m('MULTIPLY',e,s.rng(s.noise(co,sc,7,.72),.32,.68,.15,2.2))   # noise only modulates the edge: flat areas never wear
        return s.rng(e,lo,hi)
def new(name):
    m=bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes=True
    m.node_tree.nodes.clear();t=NT(m.node_tree);return m,t,t('OutputMaterial')
def fin(t,o,col,rough,nrm=None,**kw):
    p=t('BsdfPrincipled',{'Base Color':col if isinstance(col,bpy.types.NodeSocket) else (*col,1),'Roughness':rough,**{k.replace('_',' '):v for k,v in kw.items()}})
    if nrm: t.l.new(nrm,p.inputs['Normal'])
    t.l.new(p.outputs[0],o.inputs[0]);return p
def add_translucent(t,o,p,col,f):
    tr=t('BsdfTranslucent',{0:col if isinstance(col,bpy.types.NodeSocket) else (*col,1)});x=t('MixShader',{0:f,1:p.outputs[0],2:tr.outputs[0]});t.l.new(x.outputs[0],o.inputs[0])
# ---------- ready recipes (object space, metres; `s` = feature size multiplier)
def metal(name,col=(.62,.61,.59),rough=.28,brushed=None,dirt=.5,s=1.):
    m,t,o=new(name);co=t.obj();f=t.noise(t.scale(co,brushed),1.,4,.7) if brushed else t.noise(co,900/s,3,.6)
    c=t.mix(t.mul(t.rng(t.noise(co,70/s,8,.7),.5,.68),dirt),col,tuple(x*.45 for x in col));sm=t.rng(t.noise(co,38/s,6,.65,.6),.35,.7,-.05,.13)
    r=t.m('ADD',t.rng(f,.3,.7,rough-.06,rough+.09),sm);b=t.bump(f,.12,.00004*s);b=t.bump(t.noise(co,60/s,3),.05,.0004*s,b);fin(t,o,c,r,b,Metallic=1.);return m
def painted(name,col,under=(.62,.42,.17),rough=.33,wear=1.,r=.0008,s=1.,grain=.35):
    """paint over metal, rubbed through on the edges"""
    m,t,o=new(name);co=t.obj();e=t.m('MINIMUM',t.mul(t.edge(r,.03/max(wear,.01),.13/max(wear,.01),co,190/s),1.),1.);sc=t.mul(t.rng(t.noise(t.scale(co,(1,9,3),(0,0,.5)),60/s,5,.8),.70,.73),t.rng(t.noise(co,24/s,3),.5,.6),wear*.7);e=t.m('MAXIMUM',e,t.m('MINIMUM',sc,1.))
    c=t.mix(e,t.tone(t.mix(0.,col,col),.35,co,45/s,.75,1.25),t.mix(t.noise(co,300/s,4),tuple(x*.7 for x in under),under))
    rr=t.m('ADD',t.rng(t.noise(co,30/s,7,.7,.8),.35,.7,rough-.07,rough+.16),t.mul(e,-.05));b=t.bump(t.noise(co,1500/s,3,.6),grain*.3,.00005*s);b=t.bump(e,.25,-.00005*s,b)
    fin(t,o,c,rr,b,Metallic=e,**{'Coat Weight':.12});return m
def leather(name,col=(.018,.017,.016),s=1.):
    m,t,o=new(name);co=t.obj();w=t('VectorMath',{0:co,1:t('VectorMath',{0:t('TexNoise',{'Vector':co,'Scale':700/s}).outputs[1],'Scale':.0007*s},operation='SCALE').outputs[0]},operation='ADD').outputs[0]
    v=t.voro(w,1050/s,'DISTANCE_TO_EDGE');h=t.rng(v,.0,.22);e=t.edge(.0012,.05,.4,co,200/s);c=t.mix(h,tuple(x*.4 for x in col),t.tone(t.mix(0.,col,col),.5,co,60/s));c=t.mix(t.mul(t.rng(t.noise(co,40/s,6,.7),.5,.7),.35),c,tuple(min(1,x*3+.012) for x in col))
    b=t.bump(h,.75,.00022*s);b=t.bump(t.noise(co,2600/s,3),.3,.00005*s,b);fin(t,o,c,t.rng(t.noise(co,55/s,6,.7),.3,.7,.42,.64),b,**{'Specular IOR Level':.38});return m
def wood(name,a=(.10,.050,.022),b=(.33,.185,.090),rough=.42,axis=0,ring=26.,s=1.,wear=.5,plank=None):
    m,t,o=new(name);co=t.obj();k=[1.,1.,1.];k[axis]=.10;q=t.scale(co,tuple(k))
    if plank: # shift the figure per board; attribute 'board' is a random number per plank
        r=t.attr(plank);q=t('VectorMath',{0:q,1:t('CombineXYZ',{0:t.mul(r,13.),1:t.mul(r,7.),2:t.mul(r,29.)}).outputs[0]},operation='ADD').outputs[0]
    w=t.noise(q,7/s,4,.5,.4);g=t.m('FRACT',t.mul(w,ring*.55));g=t.m('SMOOTH_MIN',t.rng(g,0,.85),t.rng(g,1.,.85),.1);k2=[520.,520.,520.];k2[axis]=16.;f=t.noise(t.scale(q,(1,1,1)) if 0 else t.scale(co,tuple(x/s for x in k2)),1.,5,.7);k3=[1300.,1300.,1300.];k3[axis]=75.;pore=t.rng(t.noise(t.scale(co,tuple(x/s for x in k3)),1.,3,.6),.585,.66)
    c=t.mix(t.m('ADD',t.mul(g,.42),t.rng(f,.3,.7,-.05,.60)),b,a);c=t.tone(c,.6,co,22/s,.65,1.3)
    if plank: c=t.mix(.55,c,t.mix(t.attr(plank),(.62,.60,.58),(1.35,1.33,1.30)),'MULTIPLY')
    c=t.mix(t.mul(pore,.6),c,tuple(x*.35 for x in a));c=t.mix(t.mul(t.rng(t.noise(co,9/s,8,.72,.7),.55,.70),wear),c,tuple(x*.6 for x in a))
    sc=t.mul(t.rng(t.noise(t.scale(co,(2,40,1),(0,0,.9)),9/s,3,.6),.71,.73),wear);r=t.m('ADD',t.rng(t.noise(co,14/s,7,.7),.3,.7,rough-.10,rough+.14),t.mul(pore,.2));b_=t.bump(f,.22,.0004*s);b_=t.bump(pore,.5,-.0002*s,b_);b_=t.bump(sc,.4,-.0002*s,b_);fin(t,o,c,r,b_);return m
def glass(name,tint=(1,1,1),ior=1.5,rough=.0,smudge=.5,s=1.):
    m,t,o=new(name);co=t.obj();r=t.m('ADD',t.mul(t.rng(t.noise(co,55/s,7,.7,1.),.52,.75),.05*smudge),rough);fin(t,o,tint,r,None,**{'Transmission Weight':1.,'IOR':ior});return m
def plain(name,col,rough=.5,s=1.,**kw): 
    m,t,o=new(name);co=t.obj();fin(t,o,t.tone(t.mix(0.,col,col),.5,co,80/s,.7,1.3),t.rng(t.noise(co,50/s,6,.7),.3,.7,max(.02,rough-.1),min(1,rough+.1)),t.bump(t.noise(co,500/s,4),.1,.0001*s),**kw);return m
def clear(name,tint=(1,1,1),ior=1.5,smudge=.4,shadow=.88,s=1.):
    """glass that lets light through: shadow rays pass as if it were thin, so no black shadows without caustics"""
    m,t,o=new(name);co=t.obj();r=t.mul(t.rng(t.noise(co,55/s,7,.7,1.),.52,.75),.05*smudge);p=fin(t,o,tint,r,None,**{'Transmission Weight':1.,'IOR':ior});tr=t('BsdfTransparent',{0:(*[v*shadow for v in tint],1)});lp=t('LightPath').outputs;f=t.m('MAXIMUM',lp['Is Shadow Ray'],lp['Is Diffuse Ray']);x=t('MixShader',{0:f,1:p.outputs[0],2:tr.outputs[0]});t.l.new(x.outputs[0],o.inputs[0]);return m
