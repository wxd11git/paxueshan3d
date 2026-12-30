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
def twig(a,b,size):
    a,b=Vector(a),Vector(b)
    stick(a,b,.009*size,'Bark',5,.002)
    d=(b-a).normalized()
    v=Vector((0,0,1)).cross(d).normalized()
    for i in range(9):
        s=a.lerp(b,i/10)
        for sign in (-1,1):
            end=s+(v*sign*R(.035,.067)+d*.061+Vector((0,0,R(-.022,.03))))*size
            stick(s,end,.013*size,random.choice(['Fir_needles','Forest_wool','Fir_needles']),4,.0006)

def valley(x,y):
    return -5.4+.26*(y-23)+1.1*sin(.089*x+.083*y)+1.22*cos(y*.196+x*.137)+.26*sin(.41*x-.15*y)+.13*sin(y*.61+.35*x)-max(0,y-66)*1.16-1.35*max(0,abs(x)-45)-max(0,31-y)*1.1

random.seed(984)
def run(fn,n,r,material,steps=False):
    for i in range(n):
        p,q=fn(i/n),fn((i+1)/n)
        stick(p,q,r,material,8)
        if steps and i%3==1:ball(*p,.026,'Linen_glow')
# Undulating banks and clusters of clear ice on the front fascia
for sign in [-1,1]:
    ztop=lambda t:9.81-3.87*t
    bank=[];faces=[]
    for i in range(145):
        t=i/144
        height=.135+.043*cos(15*t)+.023*sin(55*t)+R(-.012,.012)
        for j in range(12):
            a=2*pi*j/12
            bank.append((5.45+sign*5.26*t,-2.21+.23*cos(a),ztop(t)+.062+height*sin(a)))
            if i:
                m=12*i+j;n=12*i+(j+1)%12
                faces.append((m-12,n-12,n,m) if sign>0 else (m,n,n-12,m-12))
    add(bank,faces,'Wind_packed_snow')
    for j in range(92):
        t=R(.015,.983)
        x=5.45+sign*t*5.26;y=-2.32+R(-.06,.045);z=ztop(t)+.04
        size=.06+R(.1,.5)*(.6+.4*cos(17*t))*(.4+t)
        stick((x,y,z),(x+.014,y-.02,z-size),R(.012,.041),'Blue_ice',6,.001)
    for i in range(21):
        t=(i+.5)/21
        x=5.45+sign*t*5.16
        z=9.21-3.79*t
        stick((x,-2.207,z),(x,-2.207,z-.085),.011,'Charcoal_steel')
        ball(x,-2.207,z-.102,.032,'Linen_glow')
# Gable truss with a brass compass star
stick((5.45,-1.48,7.5),(5.45,-1.48,9.21),.08,'Walnut',8)
for sign in [-1,1]:
    stick((5.45,-1.48,7.2),(5.45+sign*1.29,-1.48,8.25),.075,'Honey_oak',8)
    stick((5.45,-1.48,7.5),(5.45+sign*2.25,-1.48,7.5),.073,'Walnut')
stick((5.45,-1.53,7.97),(5.45,-1.63,7.97),.51,'Walnut',32)
run(lambda t:(5.45+.494*cos(t*2*pi),-1.655,7.97+.494*sin(t*2*pi)),48,.023,'Brushed_brass')
for j in range(8):
    a=pi*j/4;r=.445 if j%2==0 else .284
    def pt(a,r):return (5.45+r*cos(a),-1.668,7.97+r*sin(a))
    add([pt(a,r),pt(a-.62,.107),pt(a+.62,.107)],[(0,2,1)],'Linen_glow')
ball(5.45,-1.67,7.97,.066,'Brushed_brass')
# Snow, greenery and brass ties on the front railing
for x1,x2 in [(.88,1.79),(4.24,5.40),(5.40,7.65),(7.65,9.97)]:
    length=x2-x1
    stick((x1,-1.45,4.027),(x2,-1.45,4.027),.067,'Wind_packed_snow',10)
    def gar(t):return (x1+length*t,-1.531,3.985-.15*length*sin(pi*t))
    run(gar,18,.029,'Fir_needles')
    for j in range(28):
        t=j/28
        x,y,z=gar(t)
        twig((x,y,z),(x+.098,y-.032,z+R(-.105,.105)),1.17)
        if j%3==0:ball(x,y-.056,z+.013,.027,'Luminous_strips')
        if j%5==0:ball(x,y-.049,z-.051,.042,'Cognac')
# Timber posts with stone footings and lantern sconces
for x in [.92,5.4,9.93]:
    for z in (3.22,3.37,5.47,5.62):
        box(x,-1.34,z,.22,.234,.036,'Brushed_brass')
    for i in range(5):
        box(x,-1.25,2.11+i*.177,.54+.035*sin(i),.67,.166,'Ashlar')
    stick((x,-1.42,5.22),(x,-1.81,5.22),.023,'Charcoal_steel')
    stick((x,-1.78,5.22),(x,-1.78,5.01),.011,'Brushed_brass')
    stick((x,-1.78,4.69),(x,-1.78,4.97),.083,'Linen_glow',8)
    for z in (4.68,4.975):
        box(x,-1.78,z,.204,.204,.038,'Charcoal_steel')
    stick((x,-1.78,4.99),(x,-1.78,5.097),.174,'Charcoal_steel',4,.027)
    for i in [-1,1]:
        for j in [-1,1]:box(x+.09*i,-1.78+.09*j,4.827,.013,.013,.30,'Brushed_brass')
# Fired ceramics with copper rims and larch coasters
for x,y in [(6.27,4.33),(6.88,4.11)]:
    stick((x,y,3.531),(x,y,3.549),.105,'Bark',32)
    for z,r in [(3.553,.0738),(3.65,.0737),(3.658,.0735)]:
        stick((x,y,z),(x,y,z+.003),r,'Brushed_brass',36)
    for i in range(14):
        a=i*2*pi/14
        def dot(t,z):return (x+.0734*cos(t),y+.0734*sin(t),z)
        for q in [-1,1]:stick(dot(a,3.611),dot(a+.16*q,3.59),.00165,'Forest_wool',4)
# Sample the upholstered fronts so the embroidery hugs the actual cushions.
from mathutils.bvhtree import BVHTree
def sample_mesh(n):
    bpy.ops.import_scene.fbx(filepath=str(root/(n+'.fbx')))
    ob=next(o for o in bpy.context.selected_objects if o.type=='MESH')
    pts=[ob.matrix_world@v.co for v in ob.data.vertices]
    tree=BVHTree.FromPolygons(pts,[tuple(f.vertices) for f in ob.data.polygons])
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    for m in list(bpy.data.materials):bpy.data.materials.remove(m)
    return tree
sofa=sample_mesh('Chalet')
for y,z,rx,ry in [(3.79,3.84,.221,.194),(4.71,3.84,.124,.205),(5.63,3.84,.237,.208)]:
    def sew(u,v):
        hit=sofa.ray_cast((5.30,y+rx*u,z+ry*v),(-1,0,0),.55)[0]
        if hit is None:raise ValueError((u,v,y,z))
        return hit+Vector((.003,0,0))
    for i in range(8):
        a=i*pi/4
        run(lambda t:sew(.87*t*cos(a),.87*t*sin(a)),8,.0056,'Oatmeal_boucle')
        for s in [-1,1]:
            run(lambda t:sew(.44*cos(a)+.32*t*cos(a+s*.87),.44*sin(a)+.32*t*sin(a+s*.87)),5,.0041,'Oatmeal_boucle')
# Extra lining behind the plank joints.
box(9.755,3.47,4.583,.021,6.9,3.17,'Walnut')
# Small tea service
stick((6.51,3.914,3.531),(6.51,3.914,3.554),.179,'Porcelain',40,.201)
run(lambda t:(6.51+.198*cos(t*2*pi),3.914+.198*sin(t*2*pi),3.555),48,.0036,'Brushed_brass')
for x,y,z in [(6.45,3.84,3.554),(6.586,3.95,3.554),(6.44,3.991,3.554),(6.49,3.91,3.581)]:
    stick((x,y,z),(x,y,z+.024),.075,'Honey_oak',16,.067)
    for i in range(8):
        r=R(.012,.059);a=i*2.4
        ball(x+r*cos(a),y+r*sin(a),z+.024,.007,'Bark')
# Gilt binding stamps in the reading alcove.
import csv
with open(root.parent/'Temp'/'parts.csv') as f:
    for row in csv.DictReader(f):
        x,y,z,x1,y1,z1=[float(row[k]) for k in ('x','y','z','X1','Y1','Z1')]
        if abs(x1-1.805)>.002 or abs(x-1.515)>.002 or y1-y>.15 or R(0,1)<.22:continue
        for t in [.046,.089,.884]:
            box(x1+.001,(y+y1)/2,z+t*(z1-z),.004,(y1-y)*.8,.005,'Brushed_brass')
        if y1-y>.068:
            box(x1+.001,(y+y1)/2,z+.58*(z1-z),.004,(y1-y)*.65,.045,random.choice(['Walnut','Bark','Forest_wool']))
            box(x1+.004,(y+y1)/2,z+.58*(z1-z),.004,(y1-y)*.46,.004,'Brushed_brass')
# Frost on dry grass around the snow lamps and boulders.
floor=sample_mesh('Snowfield')
slope=sample_mesh('Ascent')
for cx,cy in [(-3.4,-14.8),(.3,-15.3),(1.5,-11.6),(-3.05,-11.5),(2.7,-8.1),(-1.6,-8.6),(5.4,-6.3),(7.4,-4.7),(10,-6),(-.73,-4.3),(1.1,9.5),(5.7,10.1),(10.7,9)]:
    for j in range(11):
        x=cx+R(-.65,.65);y=cy+R(-.54,.54)
        heights=[obj.ray_cast((x,y,20),(0,0,-1))[0] for obj in [floor,slope]]
        z=max(pt.z for pt in heights if pt is not None)
        for k in range(6):
            start=Vector((x+R(-.035,.035),y+R(-.035,.035),z-.025))
            mid=start+Vector((R(-.048,.05),R(-.042,.055),R(.056,.17)))
            end=mid+(mid-start)*.61+Vector((.042,0,-.023))
            stick(start,mid,.006,'Bark',4,.004)
            stick(mid,end,.004,'Honey_oak',4,.002)
            if k%2==0:stick(mid.lerp(end,.5),end,.009,'Wind_packed_snow',5,.004)

# Lines of lamps and fences mark the route between the hamlets.
def road(x):return 44.+2.35*sin(.22*x+1.)+1.21*cos(.47*x+.62)
for i in range(40):
    x=-32+i*1.75;y=road(x);z=valley(x,y)
    stick((x,y,z-.26),(x,y,z+.79),.035,'Bark')
    stick((x,y,z+.67),(x,y,z+.89),.089,'Luminous_strips')
    stick((x,y,z+.88),(x,y,z+1.0),.151,'Graphite_schist',5,.02)
    if i<39 and (i%6) not in (1,2):
        x1=x+1.75;y1=road(x1);z1=valley(x1,y1)
        for h in [.23,.49]:stick((x,y,z+h),(x1,y1,z1+h),.026,'Bark')
save(mesh('HearthAndPines',verts,polys,ids,slots,False),'HearthAndPines')
print('RESULT',len(polys),slots)

