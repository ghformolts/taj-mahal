"""Taj Mahal / A Monument Takes Shape.

Procedural, editable reconstruction study. Dimensions are metres.
Run: blender -b --python work/build.py -- [--render FRAME] [--preview]
No external assets, scripts, credentials or paid services are required.
Architectural measurements and interpretation limits: research/README.md.
"""
import bpy, math, random, json, sys, pathlib
from mathutils import Vector
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[1]
FPS = 24
random.seed(1632)
TAU = math.tau
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.unit_settings.system = 'METRIC'
S.render.engine = 'BLENDER_EEVEE'
S.render.resolution_x, S.render.resolution_y = 1280, 720
S.render.resolution_percentage = 100
S.render.fps = FPS
S.frame_start, S.frame_end = 1, 2880
S.render.image_settings.file_format = 'PNG'
S.render.image_settings.color_mode = 'RGB'
S.render.film_transparent = False
S.render.fps_base = 1
S.view_settings.view_transform = 'AgX'
S.view_settings.look = 'AgX - Medium High Contrast'
S.view_settings.exposure = -.15
if hasattr(S, 'eevee'):
    S.eevee.taa_render_samples = 24
    S.eevee.use_raytracing = True
S.render.image_settings.color_depth = '8'

def rgba(h):
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in c)+(1,)

def material(name, col, rough=.6, noise=0, metal=0):
    m=bpy.data.materials.new(name); m.diffuse_color=rgba(col); m.use_nodes=True
    n=m.node_tree.nodes; l=m.node_tree.links; p=n.get('Principled BSDF')
    p.inputs['Base Color'].default_value=rgba(col);p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if noise:
        tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=2.4
        tex.inputs['Detail'].default_value=3
        coord=n.new('ShaderNodeTexCoord');l.new(coord.outputs['Object'],tex.inputs['Vector'])
        ramp=n.new('ShaderNodeValToRGB'); c=rgba(col)
        ramp.color_ramp.elements[0].color=tuple(v*.76 for v in c[:3])+(1,)
        ramp.color_ramp.elements[1].color=c
        l.new(tex.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color'])
        bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.18
        bump.inputs['Distance'].default_value=noise
        l.new(tex.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],p.inputs['Normal'])
    return m

M={
 'marble':material('Makrana marble / warm ivory','E9E4D6',.33,.012),
 'trim':material('Carved marble / polished edges','F6F0E1',.28,.004),
 'stone':material('Structural masonry / construction interpretation','B98D6A',.82,.065),
 'sandstone':material('Red sandstone','A25943',.73,.04),
 'redtrim':material('Sandstone mouldings','BC755A',.65,.025),
 'dark':material('Recessed interiors','373B37',.9),
 'inlay':material('Black stone inlay borders','343C3B',.32),
 'jasper':material('Floral inlay / red stone','A7513D',.26),
 'jade':material('Floral inlay / green stone','3F675A',.3),
 'gold':material('Gilded finials','C6A25A',.28,0,.72),
 'earth':material('Alluvial ground','9C9277',.95,.15),
 'path':material('Garden stone pathways','BD967B',.85,.035),
 'grass':material('Garden planting beds','697651',.95,.07),
 'leaf':material('Cypress foliage','334D38',.85,.07),
 'leaf2':material('Orchard foliage','576A42',.9,.08),
 'wood':material('Worksite timber','6F5135',.85,.025),
 'rope':material('Natural fibre rope','A99776',.92),
 'cloth':material('Undyed cotton','DDD1B7',.94),
 'ochre':material('Ochre work garments','A37750',.91),
 'skin':material('Skin','8D5A3D',.78),
 'water':material('Water / garden channels','427C7A',.12),
 'river':material('Yamuna water / interpreted setting','637E80',.18),
}
for key in ('water','river'):
    p=M[key].node_tree.nodes.get('Principled BSDF')
    p.inputs['Metallic'].default_value=.08
    n=M[key].node_tree.nodes;l=M[key].node_tree.links
    noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=7
    noise.inputs['Roughness'].default_value=.7
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.12
    bump.inputs['Distance'].default_value=.035
    l.new(noise.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],p.inputs['Normal'])

# Subtle dressed-stone courses, oriented vertically on every facade.
m=M['marble'];n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
geo=n.new('ShaderNodeNewGeometry');dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(1,1,0)
l.new(geo.outputs['Position'],dot.inputs[0]);sep=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Position'],sep.inputs[0])
combine=n.new('ShaderNodeCombineXYZ');l.new(dot.outputs['Value'],combine.inputs['X']);l.new(sep.outputs['Z'],combine.inputs['Y'])
brick=n.new('ShaderNodeTexBrick');l.new(combine.outputs[0],brick.inputs['Vector'])
brick.inputs['Color1'].default_value=rgba('E9E4D6');brick.inputs['Color2'].default_value=rgba('E2DFD4');brick.inputs['Mortar'].default_value=rgba('C5C2B8')
brick.inputs['Scale'].default_value=1;brick.inputs['Mortar Size'].default_value=.009
brick.inputs['Brick Width'].default_value=1.3;brick.inputs['Row Height'].default_value=.62
l.new(brick.outputs['Color'],p.inputs['Base Color'])
bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.009;bump.inputs['Strength'].default_value=.3
l.new(brick.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],p.inputs['Normal'])

COL={}
def collection(name):
    if name not in COL:
        c=bpy.data.collections.new(name);S.collection.children.link(c);COL[name]=c
    return COL[name]

def animate(o,start=0,duration=.2,end=None):
    o['construction_start_seconds']=round(start,3)
    if start>0:
        f=int(start*FPS)+1
        o.hide_render=True;o.hide_viewport=True
        o.keyframe_insert('hide_render',frame=1);o.keyframe_insert('hide_viewport',frame=1)
        o.keyframe_insert('hide_render',frame=max(1,f-1));o.keyframe_insert('hide_viewport',frame=max(1,f-1))
        o.hide_render=False;o.hide_viewport=False
        o.keyframe_insert('hide_render',frame=f);o.keyframe_insert('hide_viewport',frame=f)
    if end is not None:
        o.hide_render=False;o.hide_viewport=False
        o.keyframe_insert('hide_render',frame=int(end*FPS));o.keyframe_insert('hide_viewport',frame=int(end*FPS))
        o.hide_render=True;o.hide_viewport=True
        o.keyframe_insert('hide_render',frame=int(end*FPS)+1);o.keyframe_insert('hide_viewport',frame=int(end*FPS)+1)
    return o

class Mesh:
    def __init__(self):self.v=[];self.f=[];self.mi=[]
    def poly(self,verts,m=0):
        i=len(self.v);self.v.extend(verts);self.f.append(tuple(range(i,i+len(verts))));self.mi.append(m)
    def box(self,p,s,m=0):
        x,y,z=p;a,b,c=[d/2 for d in s]
        v=[(x+u*a,y+v*b,z+w*c) for u,v,w in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
        for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:self.poly([v[i] for i in f],m)
    def lathe(self,xy,profile,m=0,n=64):
        x,y=xy
        for (z,r),(zz,rr) in zip(profile,profile[1:]):
            for i in range(n):
                a=TAU*i/n;b=TAU*(i+1)/n
                self.poly([(x+r*math.cos(a),y+r*math.sin(a),z),(x+r*math.cos(b),y+r*math.sin(b),z),(x+rr*math.cos(b),y+rr*math.sin(b),zz),(x+rr*math.cos(a),y+rr*math.sin(a),zz)],m)
    def rod(self,a,b,r,m=0,n=8,r2=None):
        a=Vector(a);b=Vector(b);d=(b-a).normalized()
        u=d.cross(Vector((0,0,1)))
        if u.length<.01:u=d.cross(Vector((0,1,0)))
        u.normalize();v=d.cross(u);r2=r if r2 is None else r2
        ends=[]
        for p,rad in [(a,r),(b,r2)]:ends.append([tuple(p+rad*(u*math.cos(TAU*i/n)+v*math.sin(TAU*i/n))) for i in range(n)])
        for i in range(n):self.poly([ends[0][i],ends[0][(i+1)%n],ends[1][(i+1)%n],ends[1][i]],m)
        self.poly(ends[0][::-1],m);self.poly(ends[1],m)
    def obj(self,name,mats,group,start=0,end=None,smooth=False):
        me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update()
        for mat in mats:me.materials.append(M[mat])
        for p,mi in zip(me.polygons,self.mi):p.material_index=mi;p.use_smooth=smooth
        o=bpy.data.objects.new(name,me);collection(group).objects.link(o);animate(o,start,end=end)
        return o

def box(name,p,s,mat,group,start=0,end=None):
    a=Mesh();a.box(p,s);return a.obj(name,[mat],group,start,end)

def lathe(name,xy,profile,mat,group,start=0,n=64):
    a=Mesh();a.lathe(xy,profile,n=n);return a.obj(name,[mat],group,start,smooth=True)

def ring(name,xy,z,r,h,mat,group,start=0,n=64):
    return lathe(name,xy,[(z,0),(z,r),(z+h,r),(z+h,0)],mat,group,start,n)

def oriented(m,origin,angle):
    cs=math.cos(angle);sn=math.sin(angle);x,y,z=origin
    m.v=[(x+u*cs-v*sn,y+u*sn+v*cs,z+w) for u,v,w in m.v]
    return m

def arch_half(z,width,height):
    # Two-centred pointed arch, with vertical jambs below the springing.
    r=width/2; rise=r*1.32; spring=height-rise
    if z<=spring:return r
    if z>=height:return 0
    c=(rise*rise-r*r)/(2*r);R=r+c
    return max(0,math.sqrt(max(0,R*R-(z-spring)**2))-c)

def arch_path(width,height,n=32):
    r=width/2;spring=height-r*1.32
    left=[(-r,0),(-r,spring)]
    for i in range(1,n+1):
        z=spring+(height-spring)*i/n;left.append((-arch_half(z,width,height),z))
    return left+[( -x,z) for x,z in left[-2::-1]]

def arch_panel(name,origin,angle,width,height,opening,oh,depth,mat,group,start=20,finish=46):
    # Explicit front spandrels, sidewalls and soffit; genuinely recessed arch.
    levels=sorted(set([0,height,oh,max(0,oh-opening*.66)]+[height*i/36 for i in range(37)]))
    for j,(z,zz) in enumerate(zip(levels,levels[1:])):
        m=Mesh();a=arch_half(z,opening,oh);b=arch_half(zz,opening,oh)
        for sign in (-1,1):
            u=sign*width/2
            m.poly([(u,0,z),(sign*a,0,z),(sign*b,0,zz),(u,0,zz)])
            if a>0 or b>0:m.poly([(sign*a,0,z),(sign*a,depth,z),(sign*b,depth,zz),(sign*b,0,zz)])
            m.poly([(u,0,z),(u,depth,z),(u,depth,zz),(u,0,zz)])
        m.poly([(-width/2,depth,z),(width/2,depth,z),(width/2,depth,zz),(-width/2,depth,zz)])
        if z>=oh:m.poly([(-width/2,0,z),(width/2,0,z),(width/2,0,zz),(-width/2,0,zz)])
        oriented(m,origin,angle)
        t=start+(finish-start)*z/height
        m.obj(name+f' / course {j:02}',[mat],group,t)
    # Arch rings trace the actual opening, rather than placing an arch decal.
    p=arch_path(opening+.23,oh+.12)
    m=Mesh()
    for a,b in zip(p,p[1:]):m.rod((a[0],-.07,a[1]),(b[0],-.07,b[1]),.115,n=6)
    oriented(m,origin,angle);m.obj(name+' / moulded arch',['trim'],group,finish+1)
    # Rectangular black stone borders frame the pishtaq. No invented calligraphy.
    m=Mesh()
    for x in (-width/2+.2,width/2-.2):m.box((x,-.035,height/2),(.13,.07,height))
    m.box((0,-.035,height-.2),(width-.25,.07,.13))
    oriented(m,origin,angle);m.obj(name+' / stone border',['inlay'],group,finish+2)
    # Inner dark arch-shaped opening, separated from the surrounding masonry.
    m=Mesh();path=arch_path(opening*.40 if oh>20 else opening*.51,10 if oh>20 else oh*.65)
    m.poly([(x,depth-.025,z+.04) for x,z in path]);oriented(m,origin,angle)
    m.obj(name+' / inner doorway',['dark'],group,finish)
    if oh>20:
        m=Mesh();path=arch_path(5.2,6.2)
        m.poly([(x,depth-.03,z+14.5) for x,z in path]);oriented(m,origin,angle)
        m.obj(name+' / upper jali opening',['dark'],group,finish)
        m=Mesh()
        for x in [i*.25 for i in range(-10,11)]:
            for z in [14.6+i*.25 for i in range(24)]:
                if abs(x)<arch_half(z-14.5,5.2,6.2):
                    m.rod((x-.1,depth-.06,z),(x+.1,depth-.06,z+.2),.018,n=4)
                    m.rod((x+.1,depth-.06,z),(x-.1,depth-.06,z+.2),.018,n=4)
        oriented(m,origin,angle);m.obj(name+' / upper jali lattice',['trim'],group,finish+2)

def cornice(name,origin,angle,width,z,group,start,mat='trim'):
    m=Mesh()
    for dz,dep,h in [(0,.32,.18),(.21,.48,.13),(.38,.62,.17)]:m.box((0,-dep/2,z+dz),(width,dep,h))
    oriented(m,origin,angle);m.obj(name,[mat],group,start)

# Terrain and the river: exact historical shoreline is not asserted.
box('Agra alluvium',(0,0,-2.1),(2200,2200,4),'earth','01 / Landscape')
box('Yamuna / interpreted north river reach',(0,230,-.08),(2200,330,.12),'river','01 / Landscape')
for i in range(65):
    x=random.uniform(-800,800);y=random.uniform(410,780)
    m=Mesh();r=random.uniform(18,45);h=random.uniform(.3,1.4)
    m.lathe((x,y),[(-.2,0),(-.2,r),(h*.6,r*.8),(h,0)],n=32)
    m.obj('Distant alluvial bank',['earth'],'01 / Landscape',smooth=True)

# Foundation wells are a documented structural type; positions here are illustrative.
for x in (-35,-17.5,0,17.5,35):
    for y in (-35,-17.5,0,17.5,35):
        lathe('Illustrative well foundation',(x,y),[(-.2,2.1),(1.9,2.1),(1.9,1.65),(-.2,1.65)],'stone','02 / Foundations',2+(x+y+70)/35,n=24)
for j in range(9):
    z=.25+j*.5
    box('Riverfront terrace / masonry lift '+str(j),(0,0,z),(300,112,.5),'sandstone','03 / Riverfront terrace',9+j*.6)
box('Terrace paving',(0,0,4.65),(300,112,.2),'path','03 / Riverfront terrace',15)
# The primary 95.65 m platform is 6 m above its adjacent terrace.
BASE=10.8
for j in range(12):
    z=4.8+(j+.5)*.5
    box('Marble platform / course '+str(j),(0,0,z),(95.65,95.65,.5),'marble','04 / Marble platform',13+j*.55)
    m=Mesh()
    for k in range(48):
        t=-46.8+k*2
        for sign in (-1,1):
            m.box((t,sign*47.84,z),(.018,.022,.49));m.box((sign*47.84,t,z),(.022,.018,.49))
    m.obj('Platform joints '+str(j),['path'],'04 / Marble platform',13+j*.55)
box('Platform cap',(0,0,BASE),(96,96,.15),'trim','04 / Marble platform',20)
for sign in (-1,1):
    for j in range(24):
        box('Side staircase',(sign*43,-48.1-j*.3,4.8+(24-j)*.25/2),(5,.32,(24-j)*.25),'marble','04 / Marble platform',20+j*.02)

# Main mausoleum: a 57.30 m chamfered square, with four cardinal pishtaqs.
HALF=28.65;CUT=9.6;FACE=2*(HALF-CUT);BODY=26.0
roof=BASE+BODY
outline=[(-HALF+CUT,-HALF),(HALF-CUT,-HALF),(HALF,-HALF+CUT),(HALF,HALF-CUT),(HALF-CUT,HALF),(-HALF+CUT,HALF),(-HALF,HALF-CUT),(-HALF,-HALF+CUT)]
for j in (4,):
    z=BASE+(j+1)*BODY/5
    m=Mesh();m.poly([(x,y,z) for x,y in outline]);m.obj('Mausoleum internal floor '+str(j),['marble'],'05 / Mausoleum',23+5*j)
for side in range(4):
    ang=side*math.pi/2
    ox=HALF*math.sin(ang);oy=-HALF*math.cos(ang)
    origin=(ox,oy,BASE)
    arch_panel('Pishtaq '+str(side),origin,ang,19.7,28.2,15.8,24.9,5.2,'marble','05 / Mausoleum',22,49)
    cornice('Pishtaq crown '+str(side),origin,ang,20.1,28.25,'05 / Mausoleum',52)
    for sign in (-1,1):
        u=sign*14.45
        for level in range(2):
            base=12.65*level
            org=(ox+u*math.cos(ang),oy+u*math.sin(ang),BASE+base)
            arch_panel('Flanking recess',org,ang,9.2,12.65,6.4,10.3,2.9,'marble','05 / Mausoleum',22+level*12,35+level*12)
        cornice('Roof eaves',(ox+u*math.cos(ang),oy+u*math.sin(ang),BASE),ang,9.4,25.55,'05 / Mausoleum',50)
    # Floral relief panels at the foot of the four facades, sculpturally interpreted.
    m=Mesh()
    for x in [-17,-12,-8.8,8.8,12,17]:
        for zz in [.6,1.6,2.6]:
            for a in range(6):
                th=TAU*a/6
                m.rod((x,-.055,zz),(x+.22*math.cos(th),-.09,zz+.22*math.sin(th)),.065,n=6,r2=.02)
    oriented(m,origin,ang);m.obj('Carved floral base panels',['trim'],'09 / Ornament',79)
    # Octagonal corner facade.
    ang2=ang+math.pi/4
    org=( (HALF-CUT/2)*math.sin(ang2)*math.sqrt(2),-(HALF-CUT/2)*math.cos(ang2)*math.sqrt(2),BASE)
    for lev in range(2):
        arch_panel('Chamfered corner recess',(org[0],org[1],BASE+lev*12.65),ang2,CUT*math.sqrt(2),12.65,7.0,10.3,3.1,'marble','05 / Mausoleum',23+lev*12,36+lev*12)
    cornice('Chamfer cornice',org,ang2,CUT*math.sqrt(2)+.2,25.55,'05 / Mausoleum',50)

# Corner guldastas: narrow pinnacles accenting the silhouette.
for x,y in outline:
    lathe('Guldasta shaft',(x,y),[(BASE,.23),(roof+.4,.23),(roof+.7,.44),(roof+1,.30),(roof+3.1,.18),(roof+3.4,.4),(roof+4.1,0)],'trim','09 / Ornament',77,n=16)

def dome(name,xy,z,r,h,start,finish,group,mat='marble',courses=32,detail=True):
    # Profile fitted to the published sectional silhouette; not a laser survey.
    knots=[(0,.78),(.07,.89),(.2,1),(.34,1.02),(.48,.95),(.61,.79),(.73,.58),(.84,.36),(.93,.17),(1,0)]
    def radius(t):
        for (a,u),(b,v) in zip(knots,knots[1:]):
            if t<=b:
                k=knots.index((a,u));q=(t-a)/(b-a)
                prev=knots[max(0,k-1)];nxt=knots[min(len(knots)-1,k+2)]
                ma=(v-prev[1])/(b-prev[0])
                mb=(nxt[1]-u)/(nxt[0]-a)
                if k==0:ma=(v-u)/(b-a)
                if k==len(knots)-2:mb=(v-u)/(b-a)
                return max(0,r*((2*q**3-3*q*q+1)*u+(q**3-2*q*q+q)*(b-a)*ma+(-2*q**3+3*q*q)*v+(q**3-q*q)*(b-a)*mb))
        return 0
    for j in range(courses):
        lo=j/courses;hi=(j+1)/courses
        prof=[(z+h*(lo+(hi-lo)*k/3),radius(lo+(hi-lo)*k/3)) for k in range(4)]
        lathe(name+f' / shell course {j:02}',xy,prof,mat,group,start+(finish-start)*lo,n=96 if r>8 else 48)
    if detail:
        m=Mesh()
        for i in range(32):
            a=TAU*i/32
            pts=[]
            for j in range(11):
                t=.79+.20*j/10;rr=radius(t)+.025
                pts.append((xy[0]+rr*math.cos(a),xy[1]+rr*math.sin(a),z+h*t))
            for a,b in zip(pts,pts[1:]):m.rod(a,b,.035,n=5)
        m.obj(name+' / lotus crown ribs',['trim'],group,finish)

def finial(xy,z,h,start,group):
    x,y=xy
    p=[(0,.25),(.13,.38),(.23,.16),(.32,.18),(.35,.36),(.42,.45),(.49,.32),(.53,.12),(.65,.11),(.69,.24),(.74,.22),(.80,.06),(1,0)]
    lathe('Gilded finial',xy,[(z+h*t,h*r*.14) for t,r in p],'gold',group,start,n=32)
    m=Mesh()
    for i in range(20):
        a=math.pi*.06+math.pi*.88*i/20;b=math.pi*.06+math.pi*.88*(i+1)/20
        m.rod((x+h*.08*math.cos(a),y,z+h*.86-h*.08*math.sin(a)),(x+h*.08*math.cos(b),y,z+h*.86-h*.08*math.sin(b)),h*.007,n=6)
    m.obj('Finial crescent',['gold'],group,start)

# The raised drum and double-dome relationship follow the published section.
for j in range(10):
    z=roof+j*.7
    lathe('Main dome drum '+str(j),(0,0),[(z,9.4),(z,10.25),(z+.7,10.25),(z+.7,9.4)],'marble','06 / Main dome',49+j*.5)
dome('Main onion dome',(0,0),roof+7,13.1,23,54,66,'06 / Main dome')
finial((0,0),roof+30,8.6,67,'06 / Main dome')

def chhatri(xy,z,r,start,group,mat='marble',h=7):
    x,y=xy
    ring('Chhatri platform',xy,z,r*1.15,.24,mat,group,start,n=32)
    m=Mesh()
    for i in range(8):
        a=TAU*i/8;p=(x+r*.79*math.cos(a),y+r*.79*math.sin(a))
        m.rod((*p,z),(*p,z+h*.48),r*.075,n=8)
        m.box((*p,z+h*.46),(r*.27,r*.27,.23))
    m.obj('Chhatri columns',[mat],group,start+.5)
    ring('Chhatri eaves',xy,z+h*.49,r*1.13,.22,mat,group,start+1,n=48)
    dome('Chhatri dome',xy,z+h*.51,r,h*.46,start+1,start+2,group,mat,courses=8,detail=False)
    finial(xy,z+h*.97,h*.3,start+2,group)

for x in (-16.4,16.4):
    for y in (-16.4,16.4):chhatri((x,y),roof,4.0,66,'07 / Roof pavilions',h=10)

# Minarets: tapered shafts, two projecting galleries, upper chhatri.
for q,(x,y) in enumerate([(-43.9,-43.9),(43.9,-43.9),(-43.9,43.9),(43.9,43.9)]):
    ring('Minaret octagonal foot',(x,y),BASE,3.6,.8,'marble','08 / Minarets',45,n=8)
    for j in range(48):
        z=BASE+.8+j*.69;rr=2.85-.019*j
        lathe(f'Minaret {q+1} / shaft course {j:02}',(x,y),[(z,rr),(z+.68,rr-.019)],'marble','08 / Minarets',46+j*.52,n=48)
    for lev in (11.8,23.0,34.0):
        z=BASE+lev;r=2.85-.028*lev
        lathe('Minaret gallery',(x,y),[(z-.5,r),(z-.13,r+.6),(z,r+.95),(z+.25,r+.95)],'trim','08 / Minarets',46+lev*.74,n=48)
        m=Mesh()
        for i in range(48):
            a=TAU*i/48;px=x+(r+.75)*math.cos(a);py=y+(r+.75)*math.sin(a)
            m.rod((px,py,z+.25),(px,py,z+1.1),.055,n=5)
        m.lathe((x,y),[(z+1.07,r+.8),(z+1.22,r+.8)],n=48)
        m.obj('Minaret gallery balustrade',['trim'],'08 / Minarets',47+lev*.74)
    chhatri((x,y),BASE+34.7,2.6,73,'08 / Minarets',h=6.5)
    m=Mesh()
    for z in (BASE+7.8,BASE+18.6,BASE+29):
        for a in range(4):
            t=a*math.pi/2;r=2.85-.028*(z-BASE)
            p=arch_path(.7,1.7)
            for k in range(len(p)-1):
                pass
            m.poly([(x+(r+.015)*math.sin(t)+u*math.cos(t),y-(r+.015)*math.cos(t)+u*math.sin(t),z+w) for u,w in p])
    m.obj('Minaret narrow windows',['dark'],'08 / Minarets',75)

# Mosque and jawab: matched massing, differentiated by their west/east locations.
for sign,title in [(-1,'Mosque / west'),(1,'Jawab / east')]:
    x=sign*113;group='10 / '+title;ang=-sign*math.pi/2
    box(title+' plinth',(x,0,5.2),(26,60,1),'sandstone',group,80)
    box(title+' core',(x,0,12.6),(23,56.6,14),'sandstone',group,82)
    # Long facade faces inward toward the tomb.
    face_x=x-sign*11.8
    for k in range(7):
        u=(k-3)*7.6
        org=(face_x,u,5.7)
        arch_panel(title+' arcade '+str(k),org,ang,7.5,14,4.6,10.5,1.2,'sandstone',group,82,87)
    for k in (-1,0,1):
        yy=k*17.2;rr=6.1 if k==0 else 5.6
        ring('Mosque dome drum',(x,yy),19.6,rr*.8,1.4,'marble',group,87)
        dome('Mosque dome',(x,yy),21,rr,7.8,87,91,group,courses=12)
        finial((x,yy),28.8,2,92,group)
    for yy in (-27,27):
        for xx in (x-10.5,x+10.5):chhatri((xx,yy),19.6,1.7,90,group,mat='sandstone',h=5)

# Charbagh: four garden quarters, cross-axes and central raised tank.
G='11 / Gardens'
box('Garden enclosure ground',(0,-207,.15),(300,300,.3),'path',G,91)
for sx in (-1,1):
    for sy in (-1,1):
        cx=sx*76;cy=-207+sy*76
        for ix in (-1,1):
            for iy in (-1,1):
                box('Quartered planting bed',(cx+ix*35.5,cy+iy*35.5,.38),(67,67,.3),'grass',G,94+(sx+sy+2)*.4)
box('Central water axis bed',(0,-207,.62),(9,285,.44),'marble',G,95)
box('Central water axis',(0,-207,.86),(7.8,284,.08),'water',G,98)
box('Cross water axis bed',(0,-207,.65),(286,6,.4),'marble',G,96)
box('Cross water axis',(0,-207,.88),(284,4.8,.06),'water',G,98)
box('Raised central tank base',(0,-207,.9),(22,22,.7),'marble',G,97)
box('Raised central tank water',(0,-207,1.29),(19,19,.08),'water',G,99)
for x,y in [(-10,-217),(10,-217),(-10,-197),(10,-197)]:
    ring('Tank corner pedestal',(x,y),1.2,.4,.8,'trim',G,99,n=16)
for y in range(-343,-64,12):
    ring('Fountain nozzle',(0,y),.9,.13,.2,'trim',G,99,n=12)

def cypress(x,y,h,start,group):
    m=Mesh();m.rod((x,y,.3),(x,y,h*.8),.16,n=7)
    m.obj('Cypress trunk',['wood'],group,start)
    m=Mesh();rings=[];count=15
    for j in range(18):
        t=j/17;z=.6+t*h
        radius=h*.105*math.sin(math.pi*t)**.65*(1-.32*t)
        rings.append([(x+radius*(1+random.uniform(-.18,.18))*math.cos(TAU*i/count),y+radius*(1+random.uniform(-.18,.18))*math.sin(TAU*i/count),z+random.uniform(-.13,.13)) for i in range(count)])
    for a,b in zip(rings,rings[1:]):
        for i in range(count):m.poly([a[i],a[(i+1)%count],b[(i+1)%count],b[i]])
    m.obj('Cypress crown',['leaf'],group,start,smooth=True)

for y in range(-340,-62,10):
    for x in (-9.5,9.5):cypress(x,y,random.uniform(6.5,9.4),99+random.uniform(0,2),G)
for sx in (-1,1):
    for row in range(4):
        for j in range(12):
            x=sx*(30+row*31);y=-77-j*24
            cypress(x,y,random.uniform(4,7),99+random.uniform(0,2),G)

# Great gate and enclosure walls form the composition's southern boundary.
for x in (-150,150):box('Garden enclosure wall',(x,-207,4),(2.2,300,8),'sandstone','12 / Gate and enclosure',93)
box('South enclosure',(0,-357,4),(300,2.2,8),'sandstone','12 / Gate and enclosure',93)
gate=(0,-356,.3)
arch_panel('Darwaza / central portal',gate,0,22,27,13,22,9,'sandstone','12 / Gate and enclosure',89,94)
for x in (-17,17):
    box('Gate side mass',(x,-352,10),(12,16,20),'sandstone','12 / Gate and enclosure',93)
    chhatri((x,-359),20,2.3,94,'12 / Gate and enclosure',h=6,mat='sandstone')
for j in range(11):chhatri((-10+j*2,-355),27.2,.6,95,'12 / Gate and enclosure',h=1.8)

# Timber scaffold: plausible staging, not a claimed archaeological reconstruction.
G='13 / Worksite interpretation'
for side in range(4):
    ang=side*math.pi/2;m=Mesh()
    for u in range(-24,25,4):
        for d in (-1.8,-4.0):m.rod((u,d,BASE),(u,d,roof+1),.1,n=7)
    for z in [BASE+3+i*3.4 for i in range(8)]:
        for d in (-1.8,-4):m.rod((-25,d,z),(25,d,z),.085,n=6)
        for u in range(-24,24,4):
            m.rod((u,-4,z),(u+4,-4,z+3.4),.065,n=6)
            m.box((u+2,-2.8,z+.12),(3.9,1.9,.09))
    oriented(m,(HALF*math.sin(ang),-HALF*math.cos(ang),0),ang)
    m.obj('Timber scaffold / interpreted',['wood'],G,25,end=79)

for x,y in [(-37,-25),(35,14),(-25,36)]:
    m=Mesh();z=BASE
    m.rod((x-2,y,z),(x,y,z+12),.23);m.rod((x+2,y,z),(x,y,z+12),.23)
    m.rod((x,y,z+11),(x+7,y,z+14),.17);m.rod((x-5,y,z),(x,y,z+12),.14)
    m.obj('Timber lifting frame / interpreted',['wood'],G,30,end=78)
    m=Mesh();m.rod((x+7,y,z+14),(x+7,y,z+6),.035,n=6)
    m.obj('Hoist rope',['rope'],G,30,end=78)
    box('Suspended dressed block',(x+7,y,z+5.5),(1.7,1.2,1),'marble',G,30,end=78)

def worker(x,y,z,theta,start=22,end=79):
    m=Mesh();h=1.65
    # Anatomical silhouette with tunic, loose trousers and cloth headwrap.
    m.lathe((0,0),[(.67,.23),(.88,.19),(1.1,.23),(1.35,.19)],m=0,n=10)
    for sign in (-1,1):
        m.rod((sign*.11,0,.74),(sign*.14,0,.16),.105,m=0,n=8)
        m.box((sign*.14,-.06,.1),(.16,.3,.13),m=1)
        m.rod((sign*.22,0,1.27),(sign*.38,-.08,1.04),.075,m=0)
        m.rod((sign*.38,-.08,1.04),(sign*.33,-.24,.88),.057,m=1)
    m.lathe((0,0),[(1.34,.065),(1.4,.11),(1.55,.115),(1.62,.07)],m=1,n=12)
    m.lathe((0,0),[(1.54,.13),(1.63,.14),(1.68,.04)],m=0,n=12)
    oriented(m,(x,y,z),theta);m.obj('Artisan / interpreted figure',['cloth' if random.random()>.3 else 'ochre','skin'],G,start,end=end,smooth=True)

for i in range(44):
    x=random.uniform(-43,43);y=random.choice([-35,-38,-41])+random.uniform(-1,1)
    worker(x,y,BASE,random.uniform(-1,1))
for i in range(14):worker(-23+i*3.5,-31,BASE+13.3,0,35,77)
for i in range(35):
    x=random.choice([-1,1])*random.uniform(50,80);y=random.uniform(-45,45)
    box('Stone stockpile',(x,y,5.25),(random.uniform(1,2.2),random.uniform(.7,1.2),.9),'marble',G,15,end=93)

# A small inlay demonstration panel on the south face. Its motifs are interpretive.
G='09 / Ornament';origin=(9.9,-28.76,BASE+1.3)
m=Mesh();m.box((0,0,1.3),(1.8,.06,2.6));oriented(m,origin,0)
m.obj('Floral inlay study / panel',['trim'],G,78)
m=Mesh()
for j in range(20):
    z=.1+j*.095;m.rod((0,-.045,z),(0,-.045,z+.095),.018,m=0,n=5)
for zz,sgn in [(.45,-1),(.7,1),(.95,-1),(1.2,1),(1.45,-1)]:
    m.rod((0,-.05,zz),(sgn*.34,-.05,zz+.23),.022,m=0,n=5)
    for k in range(7):
        a=TAU*k/7;cx=sgn*.36;cz=zz+.28
        petal=[]
        for q in range(24):
            t=TAU*q/24;rad=.15+.105*math.cos(t);width=.045*math.sin(t)
            petal.append((cx+rad*math.cos(a)-width*math.sin(a),-.061,cz+rad*math.sin(a)+width*math.cos(a)))
        m.poly(petal,m=1)
oriented(m,origin,0);m.obj('Floral stone inlay / interpretive motif',['jade','jasper'],G,79)

# Sky, low warm sun, and a broad cool fill. Scene-contained procedural materials.
world=bpy.data.worlds.new('Agra dawn');world.use_nodes=True;S.world=world
n=world.node_tree.nodes;l=world.node_tree.links;n.clear()
out=n.new('ShaderNodeOutputWorld');bg=n.new('ShaderNodeBackground');bg.inputs['Strength'].default_value=.35
sky=n.new('ShaderNodeTexSky')
sky.sky_type='MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in sky.bl_rna.properties['sky_type'].enum_items.keys() else 'NISHITA'
sky.sun_elevation=math.radians(10);sky.sun_rotation=math.radians(125)
sky.altitude=.2;sky.air_density=1.2
if hasattr(sky,'aerosol_density'):sky.aerosol_density=1.8
else:sky.dust_density=1.8
# A directional world gradient avoids a black below-horizon sky in Eevee.
coord=n.new('ShaderNodeTexCoord');separate=n.new('ShaderNodeSeparateXYZ');l.new(coord.outputs['Normal'],separate.inputs[0])
ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=0;ramp.color_ramp.elements[0].color=(.62,.71,.76,1)
ramp.color_ramp.elements[1].position=.65;ramp.color_ramp.elements[1].color=(.19,.36,.54,1)
inv=n.new('ShaderNodeMath');inv.operation='MULTIPLY';inv.inputs[1].default_value=-1
l.new(separate.outputs['Z'],inv.inputs[0]);l.new(inv.outputs[0],ramp.inputs[0]);l.new(ramp.outputs[0],bg.inputs[0]);bg.inputs['Strength'].default_value=1.25
l.new(bg.outputs[0],out.inputs[0])
ld=bpy.data.lights.new('Warm raking sun','SUN');ld.energy=3.4;ld.angle=math.radians(3);ld.color=(1,.87,.72)
o=bpy.data.objects.new('Warm raking sun',ld);collection('14 / Lighting').objects.link(o);o.rotation_euler=(math.radians(33),math.radians(-25),math.radians(-35))
ld=bpy.data.lights.new('Sky bounce','AREA');ld.energy=240000;ld.shape='DISK';ld.size=160;ld.color=(.65,.78,1)
o=bpy.data.objects.new('Sky bounce',ld);collection('14 / Lighting').objects.link(o);o.location=(-50,-70,130)
o.rotation_euler=(Vector((0,0,25))-o.location).to_track_quat('-Z','Y').to_euler()

# Camera shots are all genuine 3D moves in the saved animation.
SHOTS=[
 ('01','The riverbank',0,8,(115,-150,95),(95,-130,80),(0,0,0),(0,0,2),45),
 ('02','Foundations and terrace',8,20,(100,-125,70),(80,-115,58),(0,0,3),(0,0,8),45),
 ('03','The mausoleum rises',20,39,(106,-145,62),(84,-137,52),(0,0,20),(0,0,28),46),
 ('04','Arches and masonry',39,51,(45,-75,25),(35,-66,31),(8,-28,27),(0,-26,30),40),
 ('05','The great dome',51,68,(82,-110,88),(65,-105,81),(0,0,45),(0,0,49),53),
 ('06','Four minarets',68,78,(115,-138,67),(98,-142,60),(0,0,34),(0,0,35),46),
 ('07','Stone and ornament',78,86,(16,-43,17),(12,-41,17.5),(9.9,-28.76,13.3),(9.9,-28.76,13.3),48),
 ('08','Mosque and jawab',86,95,(205,-166,97),(178,-151,88),(35,0,29),(23,0,34),40),
 ('09','A garden of four quarters',95,104,(80,-305,160),(45,-270,145),(0,-145,5),(0,-110,12),34),
 ('10','The completed complex',104,113,(0,-258,29),(0,-230,24),(0,0,34),(0,0,34),47),
 ('11','Along the Yamuna',113,120,(-150,140,87),(-128,115,75),(0,0,35),(0,0,38),40),
]
shots=[]
for code,label,start,end,p0,p1,t0,t1,lens in SHOTS:
    data=bpy.data.cameras.new(code+' / '+label);data.lens=lens;data.clip_end=5000
    cam=bpy.data.objects.new(code+' / '+label,data);collection('15 / Cameras').objects.link(cam)
    for sec,p,t in [(start,p0,t0),(end-1/FPS,p1,t1)]:
        cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.keyframe_insert('location',frame=round(sec*FPS)+1);cam.keyframe_insert('rotation_euler',frame=round(sec*FPS)+1)
    marker=S.timeline_markers.new(label,frame=round(start*FPS)+1);marker.camera=cam
    shots.append({'id':code,'title':label,'start_frame':round(start*FPS)+1,'end_frame':round(end*FPS),'start_seconds':start,'end_seconds':end,'camera':cam.name,'lens_mm':lens})
S.camera=bpy.data.objects[shots[0]['camera']]
S['project']='Taj Mahal / A Monument Takes Shape'
S['status']='Architectural reconstruction study; construction sequence and worksite are interpretive.'
S['sources']='See research/sources.json and research/README.md'
S['units']='metres'
S['timeline']='120 seconds at 24 fps; historical span 1632-1653; shot times are editorial, not dated milestones.'
S['geometry']='Procedurally authored; no downloaded monument meshes or generative assets used.'
S.frame_set(2600)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.clip_end=5000
S.render.filepath='//../renders/frame_'
(ROOT/'evidence'/'shots.json').write_text(json.dumps(shots,indent=2))
rigs=[]
for code,label,start,end,p0,p1,t0,t1,lens in SHOTS:
    rigs.append({'shot':code,'title':label,'start_frame':round(start*FPS)+1,'end_frame':round(end*FPS),
                 'position_start_m':p0,'position_end_m':p1,'look_at_start_m':t0,'look_at_end_m':t1,
                 'lens_mm':lens,'interpolation':'Blender default Bezier interpolation between keyed endpoint transforms'})
(ROOT/'evidence'/'camera-rigs.json').write_text(json.dumps(rigs,indent=2)+'\n')
with (ROOT/'evidence'/'frame-index.csv').open('w') as f:
    f.write('frame,seconds,shot,camera\n')
    for shot in shots:
        for frame in range(shot['start_frame'],shot['end_frame']+1):f.write(f'{frame},{(frame-1)/FPS:.5f},{shot["id"]},{shot["camera"]}\n')
counts={'objects':len(bpy.data.objects),'meshes':len(bpy.data.meshes),'vertices':sum(len(m.vertices) for m in bpy.data.meshes),'polygons':sum(len(m.polygons) for m in bpy.data.meshes),'frames':2880,'fps':24}
(ROOT/'evidence'/'geometry.json').write_text(json.dumps(counts,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender'/'Taj_Mahal.blend'),compress=True)
print('BUILD_COMPLETE',json.dumps(counts),flush=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if '--render' in args:
    frame=int(args[args.index('--render')+1]);S.frame_set(frame)
    if '--preview' in args:
        S.render.resolution_percentage=60
        if hasattr(S,'eevee'):S.eevee.taa_render_samples=12
    S.render.filepath=str(ROOT/'renders'/f'test_{frame:04}.png')
    bpy.ops.render.render(write_still=True)
