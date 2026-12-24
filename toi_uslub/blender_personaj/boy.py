import bpy,math,sys,os
from mathutils import Vector as V,Matrix,Quaternion
H=os.path.dirname(os.path.abspath(__file__));pi=math.pi
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
MATS={}
def mat(k,col=None,tex=None,rough=.55,spec=.25,glow=.16,metal=0):
    if k in MATS:return MATS[k]
    m=bpy.data.materials.new(k);m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=spec;b.inputs['Metallic'].default_value=metal;b.inputs['Emission Strength'].default_value=glow
    if tex:
        t=n.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f'{H}/tex/{tex}.png',check_existing=True);n.links.new(t.outputs[0],b.inputs['Base Color']);n.links.new(t.outputs[0],b.inputs['Emission Color'])
    else:
        b.inputs['Base Color'].default_value=lin(col);b.inputs['Emission Color'].default_value=lin(col)
    MATS[k]=m;return m
def ink():
    if 'ink' in MATS:return MATS['ink']
    m=bpy.data.materials.new('ink');m.use_nodes=True;n=m.node_tree;n.nodes.clear()
    g=n.nodes.new('ShaderNodeNewGeometry');t=n.nodes.new('ShaderNodeBsdfTransparent');e=n.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=lin('#22104f')
    x=n.nodes.new('ShaderNodeMixShader');o=n.nodes.new('ShaderNodeOutputMaterial');n.links.new(g.outputs['Backfacing'],x.inputs[0]);n.links.new(e.outputs[0],x.inputs[1]);n.links.new(t.outputs[0],x.inputs[2]);n.links.new(x.outputs[0],o.inputs[0])
    MATS['ink']=m;return m
LINE=.03
class Ch:
    def __init__(s,loc=(0,0,0),rot=0,sc=1,M=None,lw=1):
        s.M=Matrix.Translation(V(loc))@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(sc,4);s.sc=sc
        if M is not None:s.M=M
    def mesh(s,vs,fs,uv,m,line=LINE):
        c0=sum((V(v) for v in vs),V())/len(vs);vol=0
        for f in fs:
            p=[V(vs[i])-c0 for i in f]
            for i in range(1,len(p)-1):vol+=p[0].dot(p[i].cross(p[i+1]))
        if vol<0:
            fs=[tuple(reversed(f)) for f in fs]
            if uv:u0=uv;uv=lambda p,k:u0(p,len(fs[p])-1-k)
        me=bpy.data.meshes.new('m');me.from_pydata([tuple(s.M@V(v)) for v in vs],[],fs);me.update()
        if uv:
            l=me.uv_layers.new()
            for p in me.polygons:
                us=[uv[me.loops[i].vertex_index] if not callable(uv) else uv(p.index,k) for k,i in enumerate(p.loop_indices)]
                for i,u in zip(p.loop_indices,us):l.data[i].uv=u
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=bpy.data.objects.new('o',me);bpy.context.collection.objects.link(o);me.materials.append(m)
        if line:
            w=line*s.sc;h=bpy.data.meshes.new('h');nv=[v.co+v.normal*w for v in me.vertices];h.from_pydata([tuple(v) for v in nv],[],[tuple(reversed(p.vertices)) for p in me.polygons]);h.polygons.foreach_set('use_smooth',[True]*len(h.polygons));h.materials.append(ink())
            q=bpy.data.objects.new('h',h);bpy.context.collection.objects.link(q);q.visible_shadow=False;q.visible_diffuse=False;q.visible_glossy=False
        return o
    def grid(s,rings,m,line=LINE,uv=None,capa=True,capb=True):
        """rings: ro'yxat[halqa][n] nuqtalar; u aylana bo'ylab"""
        R=len(rings);n=len(rings[0]);vs=[p for r in rings for p in r];fs=[];uvs=[]
        for i in range(R-1):
            for j in range(n):
                k=(j+1)%n;fs.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j));a,b=j/n,(j+1)/n;c,d=(uv or (lambda i:i/(R-1)))(i),(uv or (lambda i:i/(R-1)))(i+1);uvs.append(((a,c),(b,c),(b,d),(a,d)))
        for on,i in((capa,0),(capb,R-1)):
            if on:
                vs.append(sum((V(p) for p in rings[i]),V())/n);c=len(vs)-1
                for j in range(n):
                    k=(j+1)%n;fs.append((c,i*n+k,i*n+j) if i==0 else (c,i*n+j,i*n+k));q=0.001 if i==0 else .999;uvs.append(((j/n,q),)*3)
        return s.mesh(vs,fs,lambda p,k:uvs[p][k],m,line)
    def lathe(s,prof,m,c=(0,0,0),n=96,sq=2,line=LINE,R=None,fold=None,caps=(1,1)):
        """prof [(z,rx,ry)], u=.5 old tomon(-Y), z pastdan tepaga"""
        c=V(c);out=[]
        for i,(z,rx,ry) in enumerate(prof):
            r=[]
            for j in range(n):
                a=2*pi*j/n;x,y=-math.sin(a),math.cos(a) # u=0 orqa, .5 old
                k=(abs(x)**sq+abs(y)**sq)**(-1/sq);d=1+(fold(a,i/(len(prof)-1)) if fold else 0)
                p=V((x*k*rx*d,y*k*ry*d,z));r.append((R@p if R else p)+c)
            out.append(r)
        Z0,Z1=prof[0][0],prof[-1][0];return s.grid(out,m,line,capa=caps[0],capb=caps[1],uv=(lambda i:.001+.998*(prof[i][0]-Z0)/(Z1-Z0)) if Z1>Z0 else None)
    def tube(s,pts,rad,m,n=40,sub=14,cap=True,line=LINE,fold=0,flat=1,seed=0,up=(0,-1,0)):
        P=[V(p) for p in pts];Q=[];T=[]
        def cr(a,b,c,d,t):return .5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
        for i in range(len(P)-1):
            a=P[i-1] if i else P[0]*2-P[1];d=P[i+2] if i+2<len(P) else P[-1]*2-P[-2]
            for k in range(sub):
                t=k/sub;Q.append(cr(a,P[i],P[i+1],d,t));u=t*t*(3-2*t);T.append(rad[i]*(1-u)+rad[i+1]*u)
        Q.append(P[-1]);T.append(rad[-1]);L=len(Q);rings=[];vv=[]
        t0=(Q[1]-Q[0]).normalized();x=(V(up)-t0*V(up).dot(t0)).normalized();ot=t0
        def ring(c,t,x,r,v):
            y=t.cross(x);R=[]
            for j in range(n):
                a=2*pi*j/n;f=1
                if fold:f+=fold*(math.sin(v*38+2.2*math.sin(a+seed)+seed)*(.35+.65*(abs(v*2-1))**1.5))
                R.append(c+(x*(-math.cos(a))*flat+y*math.sin(a))*r*f)
            rings.append(R);vv.append(v)
        for i in range(L):
            t=((Q[min(i+1,L-1)]-Q[max(i-1,0)])).normalized();x=ot.rotation_difference(t)@x;ot=t
            if i==0 and cap:
                for k in range(7,0,-1):
                    g=k/7*pi/2;ring(Q[0]-t*T[0]*math.sin(g),t,x,T[0]*max(math.cos(g),.02),0)
            ring(Q[i],t,x,T[i],i/(L-1))
            if i==L-1 and cap:
                for k in range(1,8):
                    g=k/7*pi/2;ring(Q[i]+t*T[i]*math.sin(g),t,x,T[i]*max(math.cos(g),.02),1)
        return s.grid(rings,m,line,uv=lambda i:.998-.996*vv[i])
    def ball(s,c,r,m,line=LINE,R=None,n=64):
        rx,ry,rz=(r,r,r) if not hasattr(r,'__len__') else r
        return s.lathe([(-rz*math.cos(pi*i/40),max(rx*math.sin(pi*i/40),1e-4),max(ry*math.sin(pi*i/40),1e-4)) for i in range(41)],m,c,n,line=line,R=R,caps=(0,0))

def hand(c,p,d,side,palm,pose='rest',sc=1):
    """p bilak uchi, d yo'nalish, palm kaft tomoni; side +1 chap qo'l"""
    W=mat('glove',col='#fffaf6');d=V(d).normalized();palm=V(palm);palm=(palm-d*palm.dot(d)).normalized();x=d.cross(palm)*side;p=V(p)
    R=Matrix((x,palm,d)).transposed()
    c.ball(p+d*.13*sc,(.135*sc,.09*sc,.155*sc),W,R=R,line=.017)
    for i in range(4):
        o=(i-1.5)/1.5;b=p+d*(.22-.02*abs(o))*sc+x*(o*.088*sc)
        if pose=='open':sp=d+x*o*.42;pts=[b,b+sp*.10*sc,b+sp*.2*sc]
        elif pose=='fist':pts=[b,b+d*.07*sc+palm*.05*sc,b+d*.03*sc+palm*.13*sc,b-d*.05*sc+palm*.12*sc]
        else:pts=[b,b+d*.075*sc+palm*.015*sc,b+d*.13*sc+palm*.055*sc,b+d*.15*sc+palm*.11*sc]
        c.tube(pts,[.046*sc]*len(pts),W,n=20,sub=8,line=.015)
    q=x*-1;b=p+d*.09*sc+q*.1*sc
    pts=[b,b+q*.07*sc+d*.07*sc+palm*.03*sc,b+q*(.1 if pose=='open' else .05)*sc+d*.15*sc+palm*.07*sc]
    c.tube(pts,[.052*sc,.05*sc,.043*sc],W,n=20,sub=8,line=.015)
def band(c,p,d,r,h,q=1):
    """og'ir temir halqa"""
    M=mat('metal',tex='metal',rough=.28,spec=.6,glow=.05,metal=.35);d=V(d).normalized();R=V((0,0,1)).rotation_difference(d).to_matrix()
    e=.03;prof=[(-h,r*.8,r*.8),(-h,r-e,r-e),(-h+e*.6,r-e*.2,r-e*.2),(-h+e*1.6,r,r),(h-e*1.6,r,r),(h-e*.6,r-e*.2,r-e*.2),(h,r-e,r-e),(h,r*.8,r*.8)]
    c.lathe(prof,M,p,R=R,caps=(1,1));B=mat('bolt',col='#4a4f73',rough=.3,spec=.6)
    for i in range(6):
        a=i*pi/3+.5;c.ball(V(p)+R@V((math.cos(a)*r,math.sin(a)*r,0)),.036*q,B,line=.012*q,n=20)
def head(c,face,HR,HC,k=1,kind='bola'):
    c=Ch(M=c.M@Matrix.Translation(HC)@Matrix.Scale(k,4)@Matrix.Translation(V((0,.02,-4.13))),sc=c.sc,lw=1)
    sk=mat('f_'+face,tex='f_'+face,rough=.5,glow=.2);HC=V((0,-.02,4.13))
    hr=.86
    hp=lambda p:HR@V(p)+HC
    c.ball(HC,(hr,hr*.97,hr*.96),sk,R=HR,n=128)
    # quloq
    E=mat('ear',col='#fff1ea')
    for s in(-1,1):
        c.ball(hp((s*.86,.07,-.1)),(.1,.13,.17),E,R=HR,line=.018);c.ball(hp((s*.93,.02,-.1)),(.035,.06,.095),mat('earin',col='#ffc3c0'),R=HR,line=0)
    if kind!='bola':return c,hp,HC,HR
    # soch: do'ppi ostidan tutamlar
    G=mat('hair',col='#2a1c63',rough=.38,spec=.5,glow=.12)
    def sph(az,el,r):return hp((math.sin(az)*math.cos(el)*r,-math.cos(az)*math.cos(el)*r*.97,math.sin(el)*r*.96))
    N=15
    for layer,(e0,e1,rr,off) in enumerate([(.45,-.60,.87,0),(.5,-.26,.90,.5)]):
        for i in range(N):
            az=math.radians(82)+(i+off)*(math.radians(196)/(N-1))
            if az>math.radians(280):continue
            k=abs(az-pi)/math.radians(106);end=e1+(.62*k**4)+.05*math.sin(i*2.3)
            pts=[sph(az+.05*math.sin(i*1.7+t*3)*t,e0+(end-e0)*t,rr*(1+.035*math.sin(t*pi))) for t in(0,.35,.7,1)]
            c.tube(pts,[.11,.14,.115,.012],G,n=20,sub=8,line=.016,flat=.75)
    for i in range(7): # old kokil
        az=math.radians(-48+i*16);pts=[sph(az*.9,.62,.86),sph(az,.44,.9),sph(az+.13,.33-.035*(i%2),.885)]
        c.tube(pts,[.1,.1,.012],G,n=20,sub=8,line=.016,flat=.6)
    # do'ppi (to'rtburchakroq)
    z0,z1=.34,.86;pr=[]
    for i in range(15):
        t=i/14;pr.append((z0+(z1-z0)*t,.865-.13*t+.018*math.sin(t*pi),.85-.13*t+.018*math.sin(t*pi)))
    tilt=HR@Matrix.Rotation(-.09,3,'X')
    c.lathe(pr,mat('cap',tex='cap',rough=.62),HC+HR@V((0,.03,.0)),sq=2.7,R=tilt)
    top=[(z1-.02,.75,.735)]+[(z1+.10*math.sin(t*pi/2),.735*math.cos(t*pi/2)+.001,.72*math.cos(t*pi/2)+.001) for t in[x/12 for x in range(13)]]
    c.lathe(top,mat('captop',col='#1d1447',rough=.6),HC+HR@V((0,.03,0)),sq=2.5,R=tilt,fold=lambda a,v:-.045*abs(math.cos(2*a))**10*0,caps=(1,1))
    WS=mat('stitch',col='#ffffff')
    for k in range(4):
        a=k*pi/2+pi/4;pts=[HC+HR@V((0,.03,0))+tilt@V((math.cos(a)*.72*1.09*math.cos(t*pi/2),math.sin(a)*.71*1.09*math.cos(t*pi/2),z1+.012+.10*math.sin(t*pi/2))) for t in(.02,.3,.6,1)]
        c.tube(pts,[.017]*4,WS,n=10,sub=6,line=0)
def boy(loc=(0,0,0),rot=0,face='calm',arms=None,legs=None,headrot=(0,0),hands=('rest','rest'),palms=None):
    c=Ch(loc,rot)
    HR=Matrix.Rotation(headrot[0],3,'Z')@Matrix.Rotation(headrot[1],3,'X');head(c,face,HR,V((0,-.02,4.13)))
    # bo'yin/yoqa
    J=mat('jacket',tex='jacket',rough=.7,spec=.15)
    c.lathe([(3.28,.40,.36),(3.33,.455,.41),(3.41,.46,.415),(3.47,.42,.38)],mat('collar',col='#fff0d8',rough=.7),caps=(1,1))
    pr=[(1.86,.50,.36),(1.88,.575,.425),(1.95,.60,.445),(2.06,.60,.445),(2.10,.655,.50),(2.2,.675,.515),(2.45,.655,.49),(2.7,.64,.47),(2.95,.625,.45),(3.1,.60,.43),(3.22,.53,.395),(3.31,.43,.35),(3.36,.36,.31)]
    import bisect
    Z=[1.86+(3.36-1.86)*i/50 for i in range(51)];P2=[]
    for z in Z:
        i=max(1,min(len(pr)-1,bisect.bisect(  [q[0] for q in pr],z)));a,b=pr[i-1],pr[i];t=min(1,(z-a[0])/(b[0]-a[0]));t=t*t*(3-2*t) if i in(1,4) else t;P2.append((z,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t))
    c.lathe(P2,J,sq=2.35,fold=lambda a,v:.012*math.sin(a*5+v*17)*math.sin(min(1,max(0,(v-.14)/.3))*pi)+.008*math.sin(a*9-v*11)*(v>.16))
    # oyoqlar
    A1,A2=mat('leg1',tex='leg1',rough=.75,spec=.1),mat('leg2',tex='leg2',rough=.75,spec=.1)
    legs=legs or [((-.29,0,1.98),(-.31,-.05,1.17),(-.33,.02,.42),-.12),((.29,0,1.98),(.31,-.05,1.17),(.33,.02,.42),.12)]
    for h,k,f,ta in legs:
        h,k,f=V(h),V(k),V(f);c.tube([h,h.lerp(k,.5),k],[.265,.255,.225],A1,fold=.022,seed=h.x*9);c.tube([k+(h-k).normalized()*.03,k.lerp(f,.5),f],[.228,.215,.225],A2,fold=.028,seed=h.x*5+1)
        d=(f-k).normalized();band(c,f-d*.12,d,.285,.115)
        shoe(c,f+V((0,0,-.2)),ta,d)
    # qo'llar
    B1,B2=mat('sleeve1',tex='sleeve1',rough=.7,spec=.15),mat('sleeve2',tex='sleeve2',rough=.7,spec=.15)
    arms=arms or [((-.60,0,3.06),(-.86,.06,2.42),(-.83,-.10,1.86)),((.60,0,3.06),(.86,.06,2.42),(.83,-.10,1.86))]
    for i,(a,b,w) in enumerate(arms):
        s=[-1,1][i];a,b,w=V(a),V(b),V(w);c.tube([a,a.lerp(b,.5),b],[.205,.195,.18],B1,fold=.022,seed=i*2);c.tube([b,b.lerp(w,.5),w],[.186,.19,.165],B2,fold=.026,seed=i+3)
        d=(w-b).normalized();c.lathe([(-.05,.12,.12),(-.05,.15,.15),(-.03,.168,.168),(.03,.168,.168),(.05,.15,.15),(.05,.1,.1)],mat('collar'),w+d*.13,R=V((0,0,1)).rotation_difference(d).to_matrix())
        band(c,w-d*.07,d,.245,.115)
        hand(c,w+d*.17,d,s,(palms[i] if palms else (-s*1,-.35,0)),hands[i])
    return c
def shoe(c,p,ta,d,sc=1):
    R=Matrix.Rotation(ta,3,'Z');W=mat('shoe',col='#ffffff');S=mat('sole',col='#e5262f');K=mat('toe',col='#ffc62b')
    L=lambda x,y,z:p+R@V((x,y,z))*sc
    def foot(prof,m,line=LINE):
        rings=[]
        for z,sx,yb,yf in prof:
            r=[]
            for j in range(48):
                a=2*pi*j/48;x,y=-math.sin(a),math.cos(a);e=2.5;k=(abs(x)**e+abs(y)**e)**(-1/e);yy=(y*k+1)/2
                r.append(L(x*k*sx*(1.0+.10*(1-yy)),yf+(yb-yf)*yy,z))
            rings.append(r)
        c.grid(rings,m,line)
    foot([(-.215,.19,.2,-.46),(-.205,.205,.225,-.485),(-.15,.21,.23,-.49),(-.135,.2,.22,-.48)],S)
    foot([(-.14,.19,.21,-.46),(-.08,.195,.215,-.465),(0,.185,.21,-.42),(.06,.17,.205,-.30),(.12,.16,.2,-.18),(.18,.15,.19,-.13)],W)
    for i in range(3):
        y=-.2-.075*i;z=.105-.04*i;c.tube([L(-.1,y,z),L(0,y-.01,z+.03),L(.1,y,z)],[.018*sc]*3,K,n=12,sub=6,line=.01)
def studio(w,h,cam,tgt,lens=60,samples=48,bg='#7a5cff',floor='#6a4be8',ortho=None):
    s=bpy.context.scene
    try:s.render.engine='CYCLES'
    except Exception:
        import addon_utils;addon_utils.enable('cycles');s.render.engine='CYCLES'
    s.cycles.samples=samples;s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.cycles.transparent_max_bounces=40;s.render.resolution_x,s.render.resolution_y=w,h;s.view_settings.view_transform='Standard'
    s.render.film_transparent=False
    wd=bpy.data.worlds.new('w');s.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=lin('#cdbfff');wd.node_tree.nodes['Background'].inputs[1].default_value=.5
    def light(kind,loc,e,col,size,t=(0,0,2.5)):
        l=bpy.data.lights.new('l',kind);l.energy=e;l.color=lin(col)[:3]
        if kind=='AREA':l.size=size
        else:l.angle=size
        o=bpy.data.objects.new('l',l);o.location=loc;o.rotation_euler=(V(t)-V(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o)
    light('SUN',(-7,-8,9),2.7,'#fff0d6',.18);light('SUN',(7,6,6),1.3,'#a98bff',.3)
    cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);co.location=cam;co.rotation_euler=(V(tgt)-V(cam)).to_track_quat('-Z','Y').to_euler();cd.lens=lens;bpy.context.collection.objects.link(co);s.camera=co
    if ortho:cd.type='ORTHO';cd.ortho_scale=ortho
    # pol+devor (egri fon)
    m=mat('bg'+bg,col=bg,rough=.95,spec=0,glow=.25);vs=[];prof=[(-14,0),(4,0)]+[(4+3*math.sin(a),3-3*math.cos(a)) for a in[pi/2*i/12 for i in range(1,13)]]+[(7,24)]
    for y,z in prof:vs+=[(-40,y,z),(40,y,z)]
    me=bpy.data.meshes.new('bg');me.from_pydata(vs,[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)]);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(m);bpy.context.collection.objects.link(bpy.data.objects.new('bg',me))
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);MATS.clear()
def render(p):
    s=bpy.context.scene;s.render.filepath=p;s.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True)

G2=lambda x,s:math.exp(-(x/s)**2)
def prof(pr,n=60):
    """silliq kesim: [(z,rx,ry)]"""
    P=[V(p) for p in pr];o=[]
    for i in range(len(P)-1):
        a=P[max(i-1,0)];b=P[i];c=P[i+1];d=P[min(i+2,len(P)-1)];k=max(2,n//len(P))
        for j in range(k):
            t=j/k;q=.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3);q.x=b.x+(c.x-b.x)*t;o.append(tuple(q))
    return o+[tuple(P[-1])]
def big(loc=(0,0,0),rot=0,face='calm',arms=None,legs=None,headrot=(0,0),hands=('fist','fist'),palms=None,kind='bola',sc=1):
    """odam bo'yli, yelkador gavda"""
    c=Ch(loc,rot,sc);bola=kind=='bola';HR=Matrix.Rotation(headrot[0],3,'Z')@Matrix.Rotation(headrot[1],3,'X')
    sk=mat('skin',col='#fffaf6',rough=.5,glow=.2);w=1 if bola else 1.16
    h=head(c,face,HR,V((0,-.12,6.82)),.80,kind)
    c.tube([(0,.06,5.6),(0,.0,6.1),(0,-.06,6.45)],[.50*w,.43*w,.42*w],sk)          # bo'yin
    d=lambda a,b:math.atan2(math.sin(a-b),math.cos(a-b))
    def chest(a,v):  # ko'krak, qorin, kurak mushaklari
        f=0
        for q in(-1,1):f+=.085*G2(d(a,pi+q*.52),.42)*G2(v-.70,.13)+.05*G2(d(a,q*.7),.5)*G2(v-.72,.16)
        f-=.045*G2(d(a,pi),.12)*G2(v-.68,.16)+.05*G2(d(a,0),.13)*G2(v-.6,.3)
        return f
    if bola:
        T=mat('jacket',tex='jacket',rough=.7,spec=.15)
        c.lathe(prof([(3.12,.80,.60),(3.17,.93,.70),(3.36,.95,.71),(3.5,.98,.73),(3.9,.96,.70),(4.4,1.03,.70),(4.95,1.20,.74),(5.35,1.20,.70),(5.7,.98,.60),(5.93,.66,.50),(6.0,.52,.45)]),T,sq=2.4,fold=lambda a,v:chest(a,v)+.010*math.sin(a*5+v*17)*(v>.14)*(v<.6))
        c.lathe([(5.9,.50,.46),(5.95,.58,.53),(6.12,.58,.53),(6.2,.53,.48)],mat('collar',col='#fff0d8',rough=.7),R=Matrix.Rotation(.12,3,'X'),c=(0,.70,.04))
    else:
        T=mat('mayka',tex='mayka',rough=.6)
        c.lathe(prof([(2.85,.30,.28),(3.02,.72,.58),(3.3,1.02,.82),(3.7,1.12,.92),(4.2,1.20,.95),(4.8,1.38,.94),(5.3,1.42,.86),(5.7,1.18,.70),(6.0,.76,.56),(6.12,.55,.48)]),T,sq=2.3,fold=lambda a,v:1.25*chest(a,v))
        g=mat('belt',col='#8a4a24',rough=.5);y=mat('gold',col='#ffc62b',rough=.3,spec=.6,metal=.2)
        c.lathe([(3.52,1.0,.8),(3.52,1.15,.93),(3.56,1.19,.965),(3.94,1.23,1.0),(3.98,1.2,.97),(3.98,1.0,.8)],g,sq=2.3)
        c.ball((0,-.98,3.75),(.40,.09,.31),y);st=[]
        import itertools
        for i in range(10):
            a=pi/2+i*pi/5;q=(.2,.09)[i%2];st.append((math.cos(a)*q,-1.12,3.75+math.sin(a)*q))
        bk=[(x,-1.02,z) for x,_,z in st];c.grid([bk,st],mat('oq',col='#ffffff'),line=.018)
    # oyoqlar
    legs=legs or [((-.44,0,3.3),(-.60,-.08,1.98),(-.70,.06,.62),-.3),((.44,0,3.3),(.60,-.08,1.98),(.70,.06,.62),.3)]
    A1,A2=(mat('leg1',tex='leg1',rough=.75,spec=.1),mat('leg2',tex='leg2',rough=.75,spec=.1)) if bola else (mat('trus',col='#4b1fa8',rough=.6),sk)
    for h0,k,f,ta in legs:
        h0,k,f=V(h0),V(k),V(f);c.tube([h0,h0.lerp(k,.3),h0.lerp(k,.7),k],[.42*w,.475*w,.42*w,.335*w],A1,fold=.014 if bola else 0,seed=h0.x*9)
        c.tube([k+(h0-k).normalized()*.04,k.lerp(f,.3),k.lerp(f,.7),f],[.335*w,.375*w,.31*w,.27*w],A2,fold=.018 if bola else 0,seed=h0.x*5+1)
        q=(f-k).normalized()
        if bola:band(c,f-q*.14,q,.40,.17,1.4)
        shoe(c,f+V((0,0,-.27 if bola else -.23)),ta,q,1.62 if bola else 1.8)
    # qo'llar
    X=1.16*w;arms=arms or [((-X,0,5.38),(-X-.52,.10,4.35),(-X-.42,-.22,3.45)),((X,0,5.38),(X+.52,.10,4.35),(X+.42,-.22,3.45))]
    B1,B2=(mat('sleeve1',tex='sleeve1',rough=.7,spec=.15),mat('sleeve2',tex='sleeve2',rough=.7,spec=.15)) if bola else (sk,sk)
    for i,(a,b,e) in enumerate(arms):
        s=[-1,1][i];a,b,e=V(a),V(b),V(e);w2=w*(1 if bola else 1.08)
        c.tube([a,a.lerp(b,.28),a.lerp(b,.62),b],[.43*w2,.45*w2,.43*w2,.30*w2],B1,fold=.014 if bola else 0,seed=i*2)
        c.tube([b,b.lerp(e,.3),b.lerp(e,.7),e],[.305*w2,.37*w2,.30*w2,.225*w2],B2,fold=.018 if bola else 0,seed=i+3)
        q=(e-b).normalized();RR=V((0,0,1)).rotation_difference(q).to_matrix()
        if bola:
            c.lathe([(-.07,.16,.16),(-.07,.21,.21),(-.04,.235,.235),(.04,.235,.235),(.07,.21,.21),(.07,.14,.14)],mat('collar'),e+q*.17,R=RR);band(c,e-q*.10,q,.35,.17,1.4)
        else:c.lathe([(-.13,.2,.2),(-.13,.27,.27),(-.1,.29,.29),(.1,.29,.29),(.13,.27,.27),(.13,.2,.2)],mat('gold'),e+q*.02,R=RR)
        hand(c,e+q*(.22 if bola else .14),q,s,(palms[i] if palms else (-s,-.35,0)),hands[i],1.75 if bola else 2.0)
    if not bola: # soch va mo'ylov
        c2,hp,HC,HR=h;G=mat('hair2',col='#2a1c63',rough=.38,spec=.5,glow=.12)
        for i in range(8):
            t=i/7;el=.9+t*1.75;p=V((0,-math.cos(el)*.8,math.sin(el)*.8));u=p.normalized();u2=(u+V((0,.35,.25))).normalized();L=.50+.16*math.sin(t*pi)
            c2.tube([hp(p*.95),hp(p+u*L*.5),hp(p+u2*L)],[.19,.16,.012],G,n=20,sub=8,line=.02)
        for s in(-1,1):c2.tube([hp((s*.0,-.86,-.30)),hp((s*.17,-.86,-.29)),hp((s*.34,-.79,-.37)),hp((s*.46,-.76,-.26))],[.085,.10,.07,.012],G,n=20,sub=8,line=.02)
    return c
