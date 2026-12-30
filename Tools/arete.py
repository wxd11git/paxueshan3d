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
def path(d):
    return -6.25+0.24*(d-4)+1.65*np.sin((d-4)*.223)-.005*(d-4)
def altitude(d):
    return 1.68+.485*(np.minimum(d,46)-4)+.23*np.sin((d-4)*.52)

# Sample across the path at boot-scale intervals and expand gradually into the gullies.
random.seed(811)
rng=np.random.default_rng(331)
def smooth(u):
    u=np.clip(u,0,1)
    return u*u*(3-2*u)
def value(x,y):
    m=np.floor(x).astype(int);n=np.floor(y).astype(int)
    fx=smooth(x-m);fy=smooth(y-n)
    a=rng.normal(size=(509,509))
    return (a[m,n]*(1-fx)+a[m+1,n]*fx)*(1-fy)+(a[m,n+1]*(1-fx)+a[m+1,n+1]*fx)*fy
def height(d,v):
    y=path(np.minimum(d,46))+v
    end=np.maximum(0,d-46)
    width=1.25+.33*np.sin(d*.59+.31*v)+.25*np.sin(d*.36+2.3)+.65*smooth((d-41)/3.5)
    side=np.hypot(v,end)
    wind=np.sin(4.8*v+1.1*d+1.6*np.sin(d*.43))
    snow=.018*wind+.012*np.cos(1.24*d+1.8*v)
    # Alternating left and right boot depressions
    step=np.round(d/.592)
    sway=.18*np.sin(d*.72)+.123*np.cos(pi*step)
    sole=np.hypot((d-step*.592)/.153,(v-sway)/.077)
    snow-=.026*smooth((1.23-sole)*2.55)*smooth((d-4)*2)*smooth((46-d)*2)
    lip=.19+.14*np.sin(d*.84+v*.9)+.052*np.sin(d*.48+v*2.2)
    cornice=lip*np.exp(-((side-width)/.54)**2)+.074*np.exp(-((side-.92)/.3)**2)
    apron=np.maximum(side-width,0)
    r=smooth((side-.93)*.55)
    snow+=r*(.04*np.cos(d*3+v*1.17)+.055*wind)
    rock=0.
    for scale,amp in [(8.7,2.4),(3.7,1.31),(1.5,.55),(.65,.23),(.28,.095)]:
        q=value((d+.28*v)/scale,(v*.78+.44*d)/scale)
        rock+=amp*(.6-abs(q))
    # Two rolling shoulders either side of an asymmetrical arête
    slope=.64+.18*np.sin(d*.28+v*.036)+.075*np.cos(v*.72+d*.63)
    Z=altitude(d)+snow+cornice-slope*apron**1.12+rock*smooth((side-1.57)/6)
    Z-=np.maximum(5.3-d,0)**2*.69
    Z-=np.maximum(0,12-d)*np.clip((side-1.55)*.21,0,1)
    Z-=np.maximum(0,d-69)*.62
    Z-=np.maximum(0,side-27)*.46
    return Z
dd=np.r_[np.linspace(3,49,901),np.linspace(49.38,90,109)]
vv=np.r_[np.linspace(0,.68,27),np.linspace(.72,2.74,43),np.linspace(2.84,7.1,38),np.linspace(7.3,18,34),np.linspace(18.6,58,50)]
vv=np.r_[-vv[:0:-1],vv]
D,V=np.meshgrid(dd,vv)
Y=path(np.minimum(D,46))+V
Z=height(D,V)
width=D.shape[1]
k=np.arange(D.size).reshape(D.shape)[:-1,:-1].ravel()
tris=np.stack([k,k+width,k+width+1,k,k+width+1,k+1],axis=1).reshape(-1,3)
data=mesh('WhiteSpine',np.stack([-D,Y,Z],2).reshape(-1,3).tolist(),tris.tolist(),[0]*len(tris),['Sunlit_glacier'],True)
save(data,'WhiteSpine')
def ground(d,v):
    j=min(len(dd)-2,max(0,np.searchsorted(dd,d)-1))
    i=min(len(vv)-2,max(0,np.searchsorted(vv,v)-1))
    return np.interp(v,vv[i:i+2],[np.interp(d,dd[j:j+2],Z[r,j:j+2]) for r in [i,i+1]])
def spot(d,v):
    return Vector((-d,float(path(min(46,d)))+v,float(ground(d,v))))
# Granite ribs with irregular sublayers, an upper lip and faceted snow caps
def bluff(d,v,r,h):
    o=spot(d,v)
    angle=R(-.64,.45)
    a=Vector((cos(angle),sin(angle),0))
    b=Vector((-sin(angle),cos(angle),0))
    n=R(.42,.9)
    layers=[(-1.7,1.25),(.06,1.14),(.55,1.),(.83,.84),(.864,.9),(.93,.88),(1.02,.71),(1.09,.37),(1.115,.03)]
    corners=R(0,.29)+np.arange(11)*2*pi/11
    radial=[R(.73,1.24) for i in corners]
    pts=[]
    for j,(lift,scale) in enumerate(layers):
        for k,theta in enumerate(corners):
            length=r*radial[k]*scale*R(.94,1.06)
            z=h*lift+.14*r*cos(theta)+.04*r*sin(3*theta)+.15*r*sin(theta)
            pts.append(o+a*(length*cos(theta)+.22*r*lift)+b*(length*n*sin(theta))+Vector((0,0,z)))
    m=len(corners)
    for layer in range(1,len(layers)):
        offset=(layer-1)*m
        faces=[(i,(i+1)%m,m+(i+1)%m,i+m) for i in range(m)]
        if layer==len(layers)-1:faces.append(tuple(range(m,2*m)))
        col='Wind_packed_snow' if layer>=5 else 'Blue_ice' if layer==4 and r>1.26 else ('Granite_faces' if layer==3 else 'Dawn_rock')
        add(pts[offset:offset+2*m],faces,col)
for d,v,r,h in [(10,-3.23,1.32,1.42),(15,3.21,1.23,2.27),(19,-4.3,1.58,2.48),(23,-3.52,1.4,1.97),(28,4.68,1.94,2.81),(32,-3.14,1.03,1.61),(36,-3.03,1.11,1.24),(40,4.95,1.7,2.01),(46,-4.85,1.79,2.9),(49.7,-1.23,1.05,1.14)]:
    bluff(d,v,r,h)
    for j in range(6):
        s=R(.15,.63)
        bluff(d+R(-1.72,1.72)*r,v+R(-.4,.85)*np.sign(v),s*r,s*h)
for i in range(420):
    d=R(6.5,63);side=random.choice([-1,1])
    v=side*R(3.9,21)
    r=R(.31,min(2.81,abs(v)*.34))
    bluff(d,v,r,r*R(.61,1.76))
for i in range(235):
    d=R(5.8,48);v=R(1.26,2.79)*random.choice([-1,1]);r=R(.041,.21)
    bluff(d,v,r,r*R(.47,.95))
# Trail beacons, bound timber and amber glass kept below eye height
beacons=[]
for i,d in enumerate([5.87,11.8,18.4,26.8,33.4,40.7,46.7]):
    v=-1.27 if i in (1,4,6) else 1.33
    p=spot(d,v)
    x,y,z=p
    beacons.append([x*100,-y*100,z*100+89])
    stick((x,y,z-.34),(x,y,z+.72),.065,'Walnut',7,.059)
    for w in [.38,.44,.67,.92]:
        stick((x,y,z+w),(x,y,z+w+.035),.082,'Charcoal_steel',10)
    stick((x,y,z+.71),(x,y,z+.925),.074,'Linen_glow',10)
    for k in range(4):
        a=k*pi*.5
        stick((x+.08*cos(a),y+.08*sin(a),z+.7),(x+.08*cos(a),y+.08*sin(a),z+.93),.009,'Brushed_brass',6)
    stick((x,y,z+.95),(x,y,z+1.06),.151,'Charcoal_steel',8,.031)
    stick((x,y,z+.98),(x,y,z+1.088),.141,'Wind_packed_snow',8,.024)
    for w in [.47,.55]:
        stick((x,y,z+w),(x,y,z+w+.05),.07,'Rescue_orange',8)
(root/'beacons.json').write_text(json.dumps(beacons))
save(mesh('RimeLedges',verts,polys,ids,slots),'RimeLedges')
print('RESULT',len(tris),len(polys),beacons)

