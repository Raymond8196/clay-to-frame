import bpy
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
    def noise(s,co,sc,det=5,ro=.55,dist=0): return s('TexNoise',{'Vector':co,'Scale':sc,'Detail':det,'Roughness':ro,'Distortion':dist}).outputs[0]
    def rng(s,x,a,b,c=0.,d=1.): return s('MapRange',{0:x,1:a,2:b,3:c,4:d}).outputs[0]
    def m(s,op,a,b=0.,c=0.): return s('Math',{0:a,1:b,2:c},operation=op).outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        n=s('Mix',data_type='RGBA',blend_type=mode);I=[i for i in n.inputs if i.enabled]
        for i,v in zip(I,(f,a,b)):
            if isinstance(v,bpy.types.NodeSocket): s.l.new(v,i)
            else: i.default_value=v if i.type=='VALUE' else (*v,1)[:4]
        return [o for o in n.outputs if o.enabled][0]
    def scale(s,co,v): return s('Mapping',{'Vector':co,'Scale':v}).outputs[0]
    def bump(s,h,st,d,nrm=None): return s('Bump',{'Height':h,'Strength':st,'Distance':d,**({'Normal':nrm} if nrm else {})}).outputs[0]
def new(name):
    m=bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes=True
    m.node_tree.nodes.clear();t=NT(m.node_tree);o=t('OutputMaterial');return m,t,o
def fin(t,o,col,rough,nrm=None,**kw):
    p=t('BsdfPrincipled',{'Base Color':col if isinstance(col,bpy.types.NodeSocket) else (*col,1),'Roughness':rough,**kw})
    if nrm: t.l.new(nrm,p.inputs['Normal'])
    t.l.new(p.outputs[0],o.inputs[0]);return p
def common(t):
    g=t('NewGeometry');co=g.outputs['Position'];z=t('SeparateXYZ',{0:co}).outputs[2];nz=t('SeparateXYZ',{0:g.outputs['Normal']}).outputs[2]
    a=t('Attribute',attribute_name='st');s=t('SeparateColor',{0:a.outputs[0]});return co,z,nz,s.outputs[0],s.outputs[1],s.outputs[2],a.outputs['Alpha']
def moss(t,col,co,z,nz,lo=.35,hi=.8,amt=1.):
    f=t.m('MULTIPLY',t.rng(nz,lo,hi),t.rng(t.noise(co,1.3,6,.65),.42,.62,0,amt))
    return t.mix(f,col,t.mix(t.noise(co,9,3),(.035,.045,.012),(.10,.11,.035)))
def stone():
    m,t,o=new('stone');co,z,nz,r,h,ht,tone=common(t)
    c=t.mix(r,(.095,.086,.075),(.285,.257,.213))
    c=t.mix(t.rng(h,.62,1,0,.75),c,(.30,.205,.125));c=t.mix(t.rng(h,.0,.22,.6,0),c,(.17,.18,.19))
    c=t.mix(t.rng(tone,0,1,0,.75),c,(.40,.355,.28))                     # dressed sandstone
    c=t.mix(.75,c,t.mix(t.noise(co,14,6,.65),(.45,.45,.45),(1.5,1.5,1.5)),'MULTIPLY')
    c=t.mix(.7,c,t.mix(t.rng(t.noise(co,.22,5,.6),.33,.67),(.55,.54,.52),(1.32,1.29,1.24)),'MULTIPLY')
    c=t.mix(.8,c,t.mix(t.rng(t.noise(co,.55,7,.68,.3),.36,.62),(.34,.335,.32),(1.25,1.21,1.14)),'MULTIPLY')
    # run-off streaks below parapets and sills
    st=t.m('MULTIPLY',t.rng(t.noise(t.scale(co,(1.7,1.7,.08)),1.,6,.62),.40,.56),t.rng(ht,.0,1.,1,.22))
    c=t.mix(t.m('MULTIPLY',st,.80),c,(.036,.034,.03))
    c=t.mix(t.rng(t.noise(co,2.3,8,.72,.4),.565,.64,0,.55),c,(.42,.42,.35)) # pale lichen
    c=t.mix(t.rng(t.noise(co,3.7,6,.7),.67,.72,0,.6),c,(.36,.19,.035))
    dz=t.m('ADD',z,t.rng(t.noise(co,.6,6,.65),.3,.7,-1.6,1.6));c=t.mix(t.rng(dz,5.4,7.8,.72,0),c,t.mix(t.noise(co,5,5),(.030,.036,.016),(.085,.085,.045)))
    c=moss(t,c,co,z,nz);c=t.mix(t.rng(z,.2,2.2,.85,0),c,(.03,.032,.022))
    b=t.bump(t('TexVoronoi',{'Vector':co,'Scale':9.},feature='SMOOTH_F1').outputs[0],.35,.035);b=t.bump(t.noise(co,8,8,.70),.75,.05,b);b=t.bump(t.noise(co,55,4,.65),.5,.010,b)
    fin(t,o,c,t.rng(t.noise(co,6,4),.3,.7,.72,.95),b,**{'Specular IOR Level':.35});return m
def mortar():
    m,t,o=new('mortar');co,z,nz,*_=common(t)
    c=t.mix(t.noise(co,1.1,6,.65),(.13,.118,.098),(.34,.31,.255));c=t.mix(t.rng(z,.2,2.2,.85,0),c,(.03,.032,.022))
    fin(t,o,c,.95,t.bump(t.noise(co,30,5,.65),.6,.03));return m
def slate():
    m,t,o=new('slate');co,z,nz,r,h,ht,tone=common(t)
    c=t.mix(r,(.030,.034,.040),(.105,.108,.112));c=t.mix(t.rng(h,.78,1,0,.7),c,(.115,.088,.075))
    c=t.mix(.6,c,t.mix(t.noise(co,5,6,.65),(.5,.5,.5),(1.5,1.5,1.5)),'MULTIPLY')
    c=t.mix(t.rng(t.noise(co,2.6,8,.72,.4),.56,.63,0,.6),c,(.33,.34,.27))
    c=t.mix(t.m('MULTIPLY',t.rng(t.noise(co,.8,7,.7),.52,.66),.75),c,(.055,.062,.02))
    fin(t,o,c,t.rng(t.noise(co,9,3),.3,.7,.42,.75),t.bump(t.noise(co,22,4),.4,.01));return m
def rock():
    m,t,o=new('rock');co,z,nz,*_=common(t);gr=t('Attribute',attribute_name='grass').outputs['Fac'];cv=t('Attribute',attribute_name='cav').outputs['Fac'];pa=t('Attribute',attribute_name='path').outputs['Fac']
    zz=t.m('ADD',z,t.rng(t.noise(co,.5,5,.6),0,1,-.55,.55));bed=t('Mapping',{'Vector':co,'Rotation':(.12,-.32,0),'Scale':(.7,.7,6)}).outputs[0]
    c=t.mix(t.rng(t.noise(co,.6,9,.70,.6),.32,.68),(.050,.046,.042),(.20,.185,.16))
    c=t.mix(.85,c,t.mix(t.rng(t.noise(bed,1.0,8,.72),.3,.7),(.35,.34,.33),(1.6,1.55,1.45)),'MULTIPLY')
    c=t.mix(.8,c,t.mix(t.rng(t.noise(co,6,8,.72),.3,.7),(.5,.5,.5),(1.5,1.5,1.5)),'MULTIPLY')
    c=t.mix(t.rng(t.noise(co,1.9,10,.78,.5),.555,.60,0,.60),c,(.36,.36,.31))
    c=t.mix(t.m('MULTIPLY',t.rng(t.noise(co,1.2,7,.72),.63,.68),t.rng(z,.9,1.6)),c,(.33,.18,.03))
    c=t.mix(t.rng(cv,.02,.16,0,.88),c,(.014,.013,.010))
    mo=t.m('MULTIPLY',t.rng(nz,.55,.9),t.m('MULTIPLY',t.rng(t.noise(co,.9,8,.72),.45,.60),t.rng(z,1.6,2.6)));c=t.mix(mo,c,t.mix(t.noise(co,7,4),(.040,.045,.012),(.12,.12,.035)))
    c=t.mix(t.rng(zz,1.15,1.6,.92,0),c,(.016,.016,.014))
    k=t.m('MULTIPLY',t.rng(zz,.35,.75,1,0),t.rng(t.noise(co,2.2,6,.7),.36,.5))
    c=t.mix(k,c,t.mix(t.noise(co,8,4),(.028,.020,.006),(.13,.082,.018)))
    g=t.m('ADD',gr,t.rng(t.noise(co,1.5,6,.7),.3,.7,-.45,.45));c=t.mix(t.rng(g,.42,.62),c,t.mix(t.noise(co,3.5,5,.6),(.045,.052,.016),(.135,.125,.045)))
    c=t.mix(t.rng(t.m('ADD',pa,t.rng(t.noise(co,2.5,6,.7),.3,.7,-.3,.3)),.45,.62),c,t.mix(t.noise(co,22,5,.7),(.085,.07,.052),(.27,.235,.185)))
    b=t.bump(t.noise(bed,1.3,8,.7),.9,.16);b=t.bump(t.noise(co,3.2,9,.72),.9,.16,b);b=t.bump(t.noise(co,24,6,.7),.7,.02,b)
    fin(t,o,c,t.rng(zz,.6,1.7,.33,.90),b,**{'Specular IOR Level':.3});return m
def grass():
    m,t,o=new('grass');a=t('Attribute',attribute_name='st');s=t('SeparateColor',{0:a.outputs[0]});i=t('ObjectInfo').outputs['Random'];co=t('NewGeometry').outputs['Position']
    c=t.mix(t.rng(t.noise(co,.35,4),.35,.65),(.05,.068,.018),(.17,.145,.055));c=t.mix(s.outputs[0],c,(.24,.19,.085));c=t.mix(t.rng(s.outputs[1],0,.5,.7,0),c,(.018,.02,.008))
    p=fin(t,o,c,.7);tr=t('BsdfTranslucent',{0:c});x=t('MixShader',{0:.3,1:p.outputs[0],2:tr.outputs[0]});t.l.new(x.outputs[0],o.inputs[0]);return m
def simple(n,col,r,**k): m,t,o=new(n);fin(t,o,col,r,**k);return m
def wood():
    m,t,o=new('wood');co=t('NewGeometry').outputs['Position'];c=t.mix(t.noise(t.scale(co,(14,14,.8)),1,6,.6),(.03,.022,.015),(.12,.085,.055));fin(t,o,c,.75,t.bump(t.noise(t.scale(co,(30,30,1)),1,4),.5,.01));return m
def water():
    m,t,o=new('water');co=t('NewGeometry').outputs['Position']
    w=t.rng(t.noise(t.scale(co,(.006,.03,1)),1,4,.55),.40,.60)             # wind lanes / calm slicks
    a=t.noise(t.scale(co,(1,1.9,1)),.75,4,.55,.3);b=t.noise(t.scale(co,(1,1.6,1)),3.4,4,.55,.2)
    n=t.bump(a,t.rng(w,0,1,.05,.30),.55);n=t.bump(b,t.rng(w,0,1,.03,.26),.09,n)
    c=t.mix(t.noise(co,.05,3),(.006,.012,.013),(.012,.021,.020));fin(t,o,c,.035,n,IOR=1.333);return m
def hill():
    m,t,o=new('hill');g=t('NewGeometry');co=g.outputs['Position'];x=t('SeparateXYZ',{0:co}).outputs;nz=t('SeparateXYZ',{0:g.outputs['Normal']}).outputs[2]
    c=t.mix(t.rng(t.noise(co,.006,8,.65),.35,.65),(.050,.052,.020),(.135,.095,.048))
    c=t.mix(t.rng(t.noise(co,.011,7,.7),.54,.62,0,.8),c,(.060,.030,.030))
    s=t.m('ADD',nz,t.rng(t.noise(co,.02,8,.72),.3,.7,-.22,.22));c=t.mix(t.rng(s,.60,.76,1,0),c,t.mix(t.noise(co,.03,7,.7),(.055,.055,.056),(.19,.185,.175)))
    h=t.m('ADD',x[2],t.rng(t.noise(co,.004,8,.7),.3,.7,-130,130));c=t.mix(t.m('MULTIPLY',t.rng(h,470,560),t.rng(s,.5,.72)),c,(.72,.75,.80))
    fin(t,o,c,.95,t.bump(t.noise(co,.03,9,.7),.7,9.));return m
def needles():
    m,t,o=new('needles');i=t('ObjectInfo').outputs['Random'];c=t.mix(i,(.012,.022,.009),(.040,.050,.018));fin(t,o,c,.8);return m

def leaf():
    m,t,o=new('leaf');i=t('ObjectInfo').outputs['Random'];co=t('NewGeometry').outputs['Position'];c=t.mix(t.noise(co,2.,4),(.012,.024,.007),(.055,.075,.018));c=t.mix(t.rng(i,.8,1,0,.8),c,(.12,.060,.02))
    p=fin(t,o,c,.42);tr=t('BsdfTranslucent',{0:c});x=t('MixShader',{0:.25,1:p.outputs[0],2:tr.outputs[0]});t.l.new(x.outputs[0],o.inputs[0]);return m
HC=(.345,.395,.47)
def haze(m,H=1.,mist=.0):
    """aerial perspective inside the shader, so edges stay clean"""
    t=NT(m.node_tree);o=[n for n in t.n if n.type=='OUTPUT_MATERIAL'][0];s=o.inputs[0].links[0].from_socket
    d=t('CameraData').outputs['View Distance'];f=t.m('SUBTRACT',1.,t.m('EXPONENT',t.m('MULTIPLY',d,-H/4300)))
    z=t('SeparateXYZ',{0:t('NewGeometry').outputs['Position']}).outputs[2]
    if mist: f=t.m('MAXIMUM',f,t.m('MULTIPLY',t.rng(d,350,1500,0,mist),t.rng(t.m('ADD',z,t.rng(t.noise(t.scale(t('NewGeometry').outputs['Position'],(1,1,3)),.004,4),.3,.7,-28,28)),0,75,1,0)))
    e=t('Emission',{0:(*HC,1),1:1.});x=t('MixShader',{0:f,1:s,2:e.outputs[0]});t.l.new(x.outputs[0],o.inputs[0])
