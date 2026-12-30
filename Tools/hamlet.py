import bpy, random, json, math
import numpy as np
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,exp
root=Path(__file__).resolve().parents[1]/'SourceArt'
random.seed(425)
R=random.uniform
bpy.ops.object.select_all(action='DESELECT')
def save(obj,name):
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.ops.export_scene.fbx(filepath=str(root/(name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
    obj.select_set(False)
def mesh(name,xyz,faces,ids,materials,smooth=False):
    data=bpy.data.meshes.new(name)
    data.from_pydata(xyz,[],faces)
    for key in materials:data.materials.append(bpy.data.materials.new('AL_'+key))
    data.polygons.foreach_set('material_index',np.array(ids,dtype=np.int32))
    data.polygons.foreach_set('use_smooth',np.full(len(faces),smooth,dtype=bool))
    data.update()
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    return obj
# Furniture, textile and pine details.
verts=[];polys=[];ids=[];slots=[]
def add(points,faces,key):
    start=len(verts)
    verts.extend(points)
    polys.extend(tuple(start+i for i in face) for face in faces)
    if key not in slots:slots.append(key)
    ids.extend([slots.index(key)]*len(faces))
def stick(a,b,r,c,n=7,r2=None):
    a,b=Vector(a),Vector(b)
    axis=(b-a).normalized()
    i=axis.orthogonal().normalized()
    j=axis.cross(i)
    ring=[i*cos(t*2*pi/n)+j*sin(t*2*pi/n) for t in range(n)]
    points=[p+v*rr for p,rr in [(a,r),(b,r if r2 is None else r2)] for v in ring]
    add(points,[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))],c)
def box(x,y,z,dx,dy,dz,c):
    add([(x+dx*a/2,y+dy*b/2,z+dz*d/2) for d in [-1,1] for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
def ball(x,y,z,r,c):
    stick((x,y,z-r),(x,y,z),r*.32,c,8,r)
    stick((x,y,z),(x,y,z+r),r,c,8,r*.32)
from mathutils.bvhtree import BVHTree
surfaces=[]
for n in ['Snowfield','Ascent']:
    bpy.ops.import_scene.fbx(filepath=str(root/(n+'.fbx')))
    for obj in bpy.context.selected_objects:
        if obj.type=='MESH':
            X=[obj.matrix_world@v.co for v in obj.data.vertices]
            print('BOUNDS',n,[tuple(round(f(a[i] for a in X),1) for i in range(3)) for f in (min,max)])
            if n in ['Snowfield','Ascent','Peaks']:
                surfaces.append(BVHTree.FromPolygons(X,[tuple(p.vertices) for p in obj.data.polygons]))
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
for m in list(bpy.data.materials):bpy.data.materials.remove(m)
def ground(x,y):
    pts=[s.ray_cast((x,y,200),(0,0,-1))[0] for s in surfaces]
    return max((p.z for p in pts if p is not None),default=-99)

random.seed(289)
def ungraded(x,y):
    return -5.4+.26*(y-23)+1.1*sin(.089*x+.083*y)+1.22*cos(y*.196+x*.137)+.26*sin(.41*x-.15*y)+.13*sin(y*.61+.35*x)-max(0,y-66)*1.16-1.35*max(0,abs(x)-45)-max(0,31-y)*1.1
sites=[(-21,53,1.95),(-18,52,1.74),(-15,50,2.08),(-11,59,1.84),(-7,55,1.7),(-4,52,2.06),(.2,55,1.81),(4,60,1.84),(12,51,2.1),(15,48,1.79),(19,50,2.15),(25,56,1.77),(30,52,1.74),(33,56,1.88),(-22,64,1.85),(6,50,1.7),(10,62,1.85),(22,62,2.02)]
def valley(x,y):
    raw=ungraded(x,y)
    if y<39 or y>72:return raw
    for a,b,w in sites:
        if abs(a-x)>4 or abs(b-y)>5:continue
        d=math.hypot((a-x)/w,(b-y)/(1.23*w))
        if d>1.91: continue
        blend=max(0,min(1,(1.91-d)/1.15))
        blend=blend*blend*(3-2*blend)
        apron=ungraded(a,b)+.033*(y-b)+.014*sin(3.5*x+y)
        raw+=blend*(apron-raw)
    return raw
def terrain(x,y):
    pts=[s.ray_cast((x,y,200),(0,0,-1))[0] for s in surfaces]
    return max([p.z*(.64 if i==2 else 1.) for i,p in enumerate(pts) if p is not None]+[valley(x,y) if y>20 else -100])
def hill():
    grid=[(i*.52,j*.52,valley(i*.52,j*.52)) for j in range(37,177) for i in range(-122,123)]
    faces=[]
    for j in range(139):
        for i in range(244):
            n=j*245+i
            faces.append((n,n+1,n+246,n+245))
    add(grid,faces,'Wind_packed_snow')
hill()
def hut(x,y,w,tower=False):
    z=terrain(x,y)+.025*w
    g=.79*w if not tower else w*2.03
    box(x,y,z+g*.5-.83,w,w*1.28,g+1.66,'Oiled_cedar')
    top=z+g
    # House foundations sit on terraced snow. A warm pool by each front door.
    box(x,y-.65*w,z+.19*w,.23*w,.055,.44*w,'Bark')
    box(x,y-.67*w,z+.31*w,.094*w,.045,.114*w,'Luminous_strips')
    box(x,y-.675*w,z+.445*w,.35*w,.17*w,.042*w,'Wind_packed_snow')
    box(x,y-.69*w,z-.007*w,w*1.25,.49*w,.10*w,'Wind_packed_snow')
    for side in (-1,1):
        box(x+.49*side*w,y-.66*w,z+.38*w,.047*w,.054,.8*w,'Bark')
    for i in range(3):
        xx=x+R(-w,w)
        yy=y-R(w,1.75*w)
        zz=terrain(xx,yy)
        stick((xx,yy,zz-.15),(xx,yy,zz+.43),.036,'Bark')
        ball(xx,yy,zz+.46,.065,'Luminous_strips')
    for side in [-1,1]:
        slope=w*(.57 if not tower else 1.15)
        vv=[(x+side*r*w,y+u*w,top+(1-r/.62)*slope+z1) for z1 in [0,.14] for u in [-.775,.775] for r in [0.,.62]]
        add(vv,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)],'Wind_packed_snow')
        for a in [-.641,.641]:
            add([(x+side*.50*w,y+a*w,top),(x,y+a*w,top+slope),(x,y+a*w,top)],[(0,1,2)],'Bark')
        for r in [-.26,.26]:
            for level in range(2 if tower else 1):
                zz=top-w*(.4+level)
                for dx in [-.045,.045]:
                    box(x+(r+dx)*w,y+side*.647*w,zz,.067*w,.035,.225*w,'Linen_glow')
                    box(x+side*.507*w,y+(r+dx)*w,zz,.037,.067*w,.225*w,'Linen_glow')
    box(x,y-.648*w,top+w*.155,.12*w,.04,.15*w,'Luminous_strips')
    if not tower:box(x+.22*w,y+.34*w,top+.395*w,.12*w,.12*w,.61*w,'Bark')
    else:
        stick((x,y,top+w*1.15),(x,y,top+w*1.55),.045,'Brushed_brass')
        ball(x,y,top+w*1.55,.086,'Linen_glow')
    print('HUT',x,y,round(z,2))

for x,y,w in sites:hut(x,y,w,w==1.7)
# Clusters of curved, snow-laden branchlets.
def fir(x,y,h,detail=False,lit=False):
    z=terrain(x,y)-.19
    if z<-12 or z>18:return
    stick((x,y,z-.6),(x,y,z+h*.97),h*.025,'Bark',7,h*.003)
    tiers=12 if detail else 7
    for j in range(tiers):
        s=j/(tiers-1)
        angle=R(-pi,pi)
        # Dense under-branches keep every tier connected at distance.
        span=h*(.145-.134*s)
        rim=[]; sides=18 if detail else 12
        for layer in range(3):
            for n in range(sides):
                aa=n*2*pi/sides+angle
                radius=span*[1.,.66,.14][layer]*(.87 if n%2 else 1.08)
                zz=z+h*(.238+.75*s)+span*[-.29,.13,.74][layer]-(n%2)*.12*span
                rim.append((x+radius*cos(aa),y+radius*sin(aa),zz))
        for tier in range(2):
            ofs=sides*tier
            add(rim,[(ofs+i,ofs+(i+1)%sides,ofs+(i+1)%sides+sides,ofs+i+sides) for i in range(sides)],'Wind_packed_snow' if tier else 'Fir_needles')
        layers=11 if detail else 6
        for k in range(layers):
            a=angle+2*pi*(k+R(-.16,.16))/layers
            d=Vector((cos(a),sin(a),0))
            b=Vector((-sin(a),cos(a),0))
            up=Vector((0,0,1))
            length=h*(.19-.165*s)*R(.77,1.21)
            width=length*R(.31,.45)
            q=Vector((x,y,z+h*(.245+.75*s+R(-.021,.021))))
            drop=R(.24,.47)*length
            for snow in [False,True]:
                if snow and R(0,1)<.12:continue
                pp=[];ff=[]
                rows=6 if detail else 3
                for l in range(rows):
                    f=l/(rows-1)
                    r=width*(.095+.92*(1-f**1.55))*R(.86,1.23)
                    mid=q+d*(f*length*(.94 if snow else 1.05))+up*(-drop*(1.7*f-.67*f*f)+(.38*width if snow else 0))
                    if snow:r*=.82
                    pp.extend([mid-b*r-up*.16*r,mid+up*r*(.54 if snow else .45),mid+b*r-up*.16*r,mid-up*r*(.12 if snow else .62)])
                    if l:
                        o=l*4
                        for w in range(4):ff.append((o-4+w,o+w,o+(w+1)%4,o-4+(w+1)%4))
                    if detail and not snow and l in [1,2,3,4]:
                        for sign in [-1,1]:
                            end=mid+b*r*1.35*sign+d*.26*length-up*width*R(.45,1.18)
                            add([mid+up*r*.23,mid+d*.19*length-up*.5*r,end,mid+b*r*.88*sign],[(0,1,2),(0,2,3),(3,2,1)],'Fir_needles')
                add(pp,ff,'Wind_packed_snow' if snow else 'Fir_needles')
            if lit and (k%2==0 or j%2==1):
                light=q+d*length*.99-up*drop
                ball(*light,.025,'Luminous_strips')
    stick((x,y,z+h*.95),(x,y,z+h*1.055),.017*h,'Wind_packed_snow',6,.003)
for i in range(395):
    x=R(-49,49); y=R(30,73)
    if abs(x)<20 and y<51 and R(0,1)<.84:continue
    if any(math.hypot(x-a,y-b)<w*1.27 for a,b,w in sites):continue
    fir(x,y,R(1.25,3.72))
for i in range(85):
    x=R(-18,34);y=R(-34,-11)
    if (abs(x)<6 and y>-24) or abs(x+1)<3.4: continue
    fir(x,y,R(1.4,5.7))
for x,y,h in [(-4,-10,4.32),(6.3,-9,3.5),(7.1,-10.7,2.62),(9.8,-13,5.1),(-6,-17,4),(-5,-19,2.45),(4,-21,3.8),(2.7,-22,1.9),(-1.25,12,5.2),(12,9.5,4.3),(14,8,3.3),(-1,0,4.1),(12,-1,5.15),(-1.7,-5.85,2.9),(7.4,-4.25,3.65)]:
    fir(x,y,h,True,(x in [7.4,12] and y<0))
for i in range(95):
    x=R(-38,38);y=R(30,44)
    if abs(x)<9 and y<40:continue
    if abs(y-(44.+2.35*sin(.22*x+1.)+1.21*cos(.47*x+.62)))>2.:fir(x,y,R(1.03,2.7))
for i in range(32):
    x=R(-29,36);y=R(58,69)
    if all(math.hypot(x-a,y-b)>w*1.6 for a,b,w in sites):fir(x,y,R(3.6,6.25))
print('RESULT woodland',len(polys),slots)
save(mesh('ValeTerraces',verts,polys,ids,slots,True),'ValeTerraces')





