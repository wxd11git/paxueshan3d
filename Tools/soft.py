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
# Evergreen wreath hung above fireplace.
for i in range(66):
    a=2*pi*i/66
    def wrist(phi,r=.522):return Vector((8.45,4.42+r*cos(phi),5.74+r*sin(phi)))
    stick(wrist(a),wrist(a+.1),.045,'Fir_needles')
    twig(wrist(a),wrist(a+.23,.52+R(-.17,.17))+Vector((-.045,0,0)),1.18)
    if i%4==0:
        x,y,z=wrist(a)
        ball(x-.09,y,z,.029,'Luminous_strips' if i%8 else 'Cognac')
for sign in [-1,1]:
    stick((8.36,4.42,5.22),(8.31,4.42+.15*sign,5.03),.028,'Velvet',8,.048)
    stick((8.36,4.42,5.22),(8.32,4.42+.135*sign,5.26),.018,'Velvet',8,.068)
for j in range(16):
    y=3.06+j*.17
    twig((8.51,y,4.86),(8.46,y+.19,4.88+R(-.05,.05)),1.5)
    ball(8.433,y,4.86,.016,'Luminous_strips')
# Hearth dog irons, split logs and glowing coals.
for i in range(11):
    y=3.67+i*.15
    stick((8.31,y,3.26),(8.31,y,3.43),.011,'Charcoal_steel')
    ball(8.31,y,3.44,.015,'Brushed_brass')
stick((8.31,3.65,3.405),(8.31,5.2,3.405),.014,'Charcoal_steel')
for i in range(14):
    x=R(8.36,8.54); y=R(3.74,4.98)
    stick((x,y,3.28),(x+.06,y+.166,3.32),.034,'Firelight' if i%3==0 else 'Bark')
# A folded, striped blanket draped over the back of the sofa.
def wool(u,v):
    x=np.interp(v,[0,.44,.53,.58,.7,.77,1],[4.214,4.22,4.25,4.33,4.52,4.605,4.633])
    z=np.interp(v,[0,.44,.53,.58,.7,.77,1],[3.45,4.003,4.106,4.165,4.162,4.1,3.77])
    return (x+.014*sin(31*u+v),4.15+u*1.15,z+.015*sin(39*u+.27*v)+.008*cos(19*u))
for i in range(56):
    for j in range(26):
        u=i/56;v=j/26
        add([wool(u,v),wool(u+1/56,v),wool(u+1/56,v+1/26),wool(u,v+1/26)],[(0,1,2,3)],'Porcelain' if i in (3,6,7,48,49,52) or j in (1,4,22,24) else 'Velvet')
    x,y,z=wool(i/56,0)
    stick((x,y,z),(x+R(-.01,.01),y+.01,z-R(.064,.103)),.005,'Oatmeal_boucle',4)
# Embroidered bands and diamond motifs on the hearth rug.
for y in (2.49,6.07):
    for o in [-.093,.093]:
        box(6.43,y+o,3.057,3.75,.026,.009,'Forest_wool')
    for j in range(26):
        x=4.63+j*.143
        add([(x-.064,y,3.059),(x,y-.078,3.059),(x+.064,y,3.059),(x,y+.078,3.059)],[(0,1,2,3)],'Porcelain' if j%2==0 else 'Velvet')
# A tiered brass reading lamp beside the shelves.
x,y=2.23,6.34
stick((x,y,3.01),(x,y,3.055),.255,'Charcoal_steel',28)
stick((x,y,3.05),(x,y,4.7),.023,'Brushed_brass',16)
stick((x,y,4.37),(x,y,4.79),.342,'Linen_glow',36,.205)
for z,r in [(4.36,.346),(4.788,.21)]:stick((x,y,z),(x,y,z+.018),r,'Brushed_brass',36)
# Warm fairy lights loop along the exposed beams and tall windows.
for y in [6.77,.21]:
    for x1,x2 in [(1.51,5.45),(5.45,9.37)]:
        for i in range(24):
            def wire(t):return (x1+t*(x2-x1),y,6.11-.48*sin(pi*t))
            a=wire(i/24);b=wire((i+1)/24)
            stick(a,b,.006,'Bark',4)
            if i%2==1:
                x,yy,z=a
                stick(a,(x,yy,z-.075),.008,'Brushed_brass',5)
                ball(x,yy,z-.094,.027,'Luminous_strips')
# Cedar porch lanterns.
for x,y,z in [(1.45,-.66,3.0),(4.76,-.81,3.0),(9.22,-.85,3.0),(8.03,3.24,3.05)]:
    box(x,y,z+.04,.26,.26,.08,'Charcoal_steel')
    box(x,y,z+.45,.28,.28,.055,'Charcoal_steel')
    stick((x,y,z+.08),(x,y,z+.34),.077,'Linen_glow',12)
    for i in (-1,1):
        for j in (-1,1):box(x+.11*i,y+.11*j,z+.25,.019,.019,.39,'Brushed_brass')
    stick((x,y,z+.47),(x,y,z+.59),.2,'Charcoal_steel',4,.047)
# Small black coffee carafe, brass band, and a serving board.
stick((6.89,4.63,3.543),(6.89,4.63,3.72),.081,'Charcoal_steel',18,.064)
stick((6.89,4.63,3.69),(6.89,4.63,3.718),.067,'Brushed_brass',18)
stick((6.89,4.63,3.66),(6.95,4.76,3.741),.026,'Charcoal_steel',10,.014)
for t in range(10):
    def handle(a):return (6.89,4.57-.066*sin(a),3.637+.076*cos(a))
    stick(handle(t*pi/10),handle((t+1)*pi/10),.011,'Walnut',6)
save(mesh('HearthRoom',verts,polys,ids,slots),'HearthRoom')
print('RESULT',slots,len(polys))
# Falling flakes carry a shared phase in UV0 and move together in the shader.
points=[];faces=[];coords=[]
for i in range(5200):
    x=R(-15,24);y=R(-20,22)
    if -.7<x<11.9 and -3.7<y<9.1: continue
    z=R(.1,14)
    radius=R(.005,.021)
    phase=R(0,1)
    width=R(.25,1.)
    for axis in [(radius,0,0),(0,radius,0)]:
        fur=Vector(axis)
        mid=Vector((x,y,z))
        k=len(points)
        points.extend([mid-fur,mid+Vector((0,0,-radius*1.35)),mid+fur,mid+Vector((0,0,radius*1.35))])
        faces.append((k,k+1,k+2,k+3))
        coords.extend([(phase,width)]*4)
flakes=mesh('Flurries',points,faces,[0]*len(faces),['Flurries'])
layer=flakes.data.uv_layers.new()
for loop in flakes.data.loops:layer.data[loop.index].uv=coords[loop.vertex_index]
save(flakes,'Flurries')

