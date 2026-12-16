import math
def new(kind,size=None,pos=None,rot=0,tile_type=None):
    size=list(size or [1,1,.5])
    obj={'kind':kind,'size':size,'pos':list(pos or [0,0,size[2]/2]),'rot':rot}
    if tile_type:
        obj['tile_type']=tile_type
    return obj

def mesh(o):
    """Vertices (metres, Z up) and outward-facing polygons."""
    w,d,h=o['size']; n=4 if o['kind']=='box' else 16
    if n==4: ring=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
    else: ring=[(w/2*math.cos(2*math.pi*i/n), d/2*math.sin(2*math.pi*i/n)) for i in range(n)]
    a=math.radians(o['rot']); c,s=math.cos(a),math.sin(a); px,py,pz=o['pos']
    v=[(px+c*x-s*y, py+s*x+c*y, pz+z) for z in (-h/2,h/2) for x,y in ring]
    f=[list(range(n))[::-1], list(range(n,2*n))]
    f+=[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]
    return v,f

def obj(scene):
    out=[]; base=1
    for i,o in enumerate(scene):
        v,f=mesh(o); out.append('o %s_%d'%(o['kind'],i))
        out+=['v %.5f %.5f %.5f'%(x,z,-y) for x,y,z in v]   # Y up for OBJ
        out+=['f '+' '.join(str(base+j) for j in face) for face in f]
        base+=len(v)
    return '\n'.join(out)+'\n'

def fbx(scene):
    """ASCII FBX 7.4 for Unreal. Blender only reads binary FBX, so use OBJ there."""
    p=lambda n,v: 'P: "%s", "int", "Integer", "",%d\n'%(n,v)
    head=('; FBX 7.4.0 project file\nFBXHeaderExtension: {\nFBXVersion: 7400\n}\n'
          'GlobalSettings: {\nVersion: 1000\nProperties70: {\n'
          +p('UpAxis',2)+p('UpAxisSign',1)+p('FrontAxis',1)+p('FrontAxisSign',-1)
          +p('CoordAxis',0)+p('CoordAxisSign',1)+p('UnitScaleFactor',100)+'}\n}\n')
    objs=[]; con=[]
    for i,o in enumerate(scene):
        v,f=mesh(o); g,m=1000+i,2000+i; name='SM_%s_%d'%(o['kind'],i)
        vs=','.join('%.5f'%c for q in v for c in q)
        idx=[j for face in f for j in face[:-1]+[-face[-1]-1]]
        objs.append('Geometry: %d, "Geometry::%s", "Mesh" {\nVertices: *%d {\na: %s\n}\n'
                    'PolygonVertexIndex: *%d {\na: %s\n}\nGeometryVersion: 124\n}\n'
                    %(g,name,len(v)*3,vs,len(idx),','.join(map(str,idx))))
        objs.append('Model: %d, "Model::%s", "Mesh" {\nVersion: 232\n}\n'%(m,name))
        con+=['C: "OO",%d,%d\n'%(g,m),'C: "OO",%d,0\n'%m]
    return head+'Objects: {\n'+''.join(objs)+'}\nConnections: {\n'+''.join(con)+'}\n'
