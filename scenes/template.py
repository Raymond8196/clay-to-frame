"""一句话说明物体和场景"""
import math, numpy as np, bpy
from kit.geo import *
from kit import mat, rig
SIZES={'mug':(.082,.082,.095)}          # 真实尺寸（米），名字对应下面的物体
CONTACT={'mug':0.}                       # 静置物体应当接触的高度
MUST_SEE=('mug','handle')                # 主机位里必须看得到的部件
CAMS={'hero':dict(loc=(.22,-.42,.20),target=(0,0,.045),lens=70,fstop=5.6),
      'macro':dict(loc=(.10,-.20,.13),target=(.02,-.03,.07),lens=80,fstop=8)}
DEVELOP=dict(ev=0.)
def build():
    # 1. 材质：颜色、粗糙度、凹凸都要有变化
    m,t,o=mat.new('stoneware');co=t.obj();z=t.xyz(co)[2]
    glaze=t.tone(t.mix(t.rng(t.noise(co,60,6),.35,.65),(.10,.17,.20),(.22,.32,.34)),.5,co,220);clay=t.tone(t.mix(0.,(.34,.23,.15),(0,0,0)),.6,co,400)
    edge=t.rng(t.m('ADD',z,t.rng(t.noise(co,45,5),.3,.7,-.004,.004)),.016,.0168);c=t.mix(edge,clay,glaze);c=t.mix(t.rng(t.noise(co,900,2),.68,.72,0,.7),c,(.05,.03,.02))
    mat.fin(t,o,c,t.mix(edge,(.85,)*3,(.22,)*3),t.bump(t.noise(co,150,5),.12,.0004))
    # 2. 形体：零件分开做，每个角都带圆角
    lathe('mug',[(1e-5,.004),(.030,.004,.002),(.033,0,.0015),(.037,0,.002),(.041,.012,.010),(.041,.090,.004),(.0405,.095,.0018),(.0372,.095,.0018),(.0368,.088,.004),(.0365,.012,.010),(1e-5,.008)],m)
    a=np.linspace(-1.25,1.25,40);tube('handle',np.stack([.040+.026*np.cos(a)-.008,0*a,.050+.027*np.sin(a)],1),.0052+.0016*np.abs(np.sin(a))**3,m,20)
    put(rbox('table',(1.6,1.2,.03),mat.wood('oak',(.13,.07,.03),(.36,.22,.12)),.002),(0,.1,-.0151))
    # 3. 光：侧面大窗光加弱补光
    rig.room(s=.3)
    for i in range(3): rig.area((-.8,.25,.30+.30*i),(0,0,.05),(.5,.26),7,(.85,.93,1))
    rig.area((.7,-.4,.4),(0,0,.05),(.5,.5),.8,(1,.85,.7))
