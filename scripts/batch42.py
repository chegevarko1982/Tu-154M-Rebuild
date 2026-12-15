import bpy,numpy as np,math,collections
from pathlib import Path
from mathutils import Vector
D=Path.cwd();sc=bpy.context.scene
o=next(o for o in sc.objects if o.get('node_id')==1684)
assert o.parent['node_id']==1685
sc.render.threads_mode='FIXED';sc.render.threads=2;sc.cycles.device='CPU'
bpy.context.preferences.filepaths.save_version=0
cam=sc.camera
def aim(obj,p,t):
 obj.location=p;obj.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
targets=[1686,1688,1690,1704,1726,1728,1730]
objs={a['node_id']:a for a in sc.objects if 'node_id' in a}
resin=objs[1684].data.materials[0]
from mathutils.bvhtree import BVHTree
def refine(o):
 src=o.data
 P=np.array([v.co[:] for v in src.vertices])*1000
 P,inv=np.unique(P,axis=0,return_inverse=True)
 offset=P.min(0)-np.array([7.17597,-16.30801,-12.60002])
 P-=offset
 F=inv[np.array([p.vertices[:] for p in src.polygons])]
 E=collections.defaultdict(list);N=np.zeros_like(P)
 for j,face in enumerate(F):
  a,b,c=P[face];nr=np.cross(b-a,c-a);nr/=np.linalg.norm(nr)
  for u,v,w in [np.roll(face,t) for t in range(3)]:
   e=P[v]-P[u];d=P[w]-P[u]
   N[u]+=nr*math.atan2(np.linalg.norm(np.cross(e,d)),np.dot(e,d))
   E[tuple(sorted((u,v)))].append(j)
 N/=np.linalg.norm(N,axis=1)[:,None]
 V=P.tolist();mid={}
 for (u,v),adj in E.items():
  p=(P[u]+P[v])/2
  d=P[v]-P[u]
  shift=(N[u]*np.dot(N[u],d)-N[v]*np.dot(N[v],d))*(-1/8)
  # Correct the rim in the plane of the flange, keeping axial seating.
  if len(adj)==1:
   shift[0]=0
   if min(abs(P[u,2]),abs(P[v,2]))<2.8:shift*=.1
  factor=min(1.,.51/(np.linalg.norm(shift)+1e-10))
  if max(abs(P[u,2]),abs(P[v,2]))<3.6:factor*=.38
  val=p+factor*shift
  mid[u,v]=mid[v,u]=len(V);V.append(val.tolist())
 V=np.array(V);V=np.clip(V,P.min(0),P.max(0))
 tris=[];uvs=[[] for l in src.uv_layers]
 split=[[0,3,5],[3,1,4],[5,4,2],[3,4,5]]
 for k,(a,b,c) in enumerate(F):
  ids=np.array([a,b,c,mid[a,b],mid[b,c],mid[c,a]])
  tris.extend(ids[split].tolist())
  for j,l in enumerate(src.uv_layers):
   u=np.array([l.data[it].uv[:] for it in src.polygons[k].loop_indices])
   uvs[j].extend(np.vstack([u,(u+np.roll(u,-1,axis=0))*.5])[split].tolist())
 # Relax only the selector. Lock the pointer and seating plane.
 T=np.asarray(tris)
 orig=V.copy()
 links=collections.defaultdict(set)
 for face in T:
  for j in face:links[j].update(set(face)-{j})
 for iteration in range(4):
  W=V.copy()
  for j,p in enumerate(V):
   near=V[list(links[j])];d=near-p;L=np.linalg.norm(d,axis=1)
   avg=np.average(d,axis=0,weights=L**-1.2)
   if p[1]>14.8 and abs(p[2])<1.6:continue
   if orig[j,0]<7.19:
    avg[0]=0
    if orig[j,1]>12 or orig[j,1]<-11.9:continue
    rad=orig[j,1:].copy();rad/=np.linalg.norm(rad)
    avg[1:]=.25*avg[1:]+.75*(12.49-np.linalg.norm(p[1:]))*rad
   if orig[j,1]<-14 and orig[j,0]>20:
    avg[2]*=.48
   W[j]+=avg*.52
  diff=W-orig
  maxds=np.where((orig[:,1]<-14)&(orig[:,0]>20),1.25,.62)
  V=orig+diff*np.minimum(1,maxds/np.maximum(np.linalg.norm(diff,axis=1),1e-8))[:,None]
 # Avoid flipped descendants on narrow source triangles.
 def cr(A):
  a,b,c=A.transpose(1,0,2);return np.cross(b-a,c-a)
 ref=np.repeat(cr(P[F]),4,axis=0)
 linear=np.vstack([P,np.array([(P[u]+P[v])/2 for u,v in E])])
 for _ in range(12):
  invalid=np.sum(cr(V[T])*ref,axis=1)<=0
  if not invalid.any():break
  idx=np.unique(T[invalid]);V[idx]=(V[idx]+linear[idx])/2
 assert not invalid.any()
 print("DELTA",np.max(np.linalg.norm(V-linear,axis=1)),np.min(np.linalg.norm(cr(V[T]),axis=1)),flush=True)
 me=bpy.data.meshes.new(src.name+'_FE04');me.from_pydata(((V+offset)*.001).tolist(),[],tris);me.update()
 for j,l in enumerate(src.uv_layers):
  lay=me.uv_layers.new(name=l.name);lay.data.foreach_set('uv',np.asarray(uvs[j],'f4').ravel())
 me.materials.append(resin)
 def attr(name,kind,val):
  a=me.attributes.new(name,'INT',kind);a.data.foreach_set('value',np.array(val,'i4'))
 attr('source_triangle','FACE',np.repeat([x.value for x in src.attributes['source_triangle'].data],4))
 attr('source_vertex','POINT',np.full(len(V),-1))
 sv=np.asarray([x.value for x in src.attributes['source_vertex'].data])
 for j in range(3):
  # Triangle corner provenance, barycentric halves with denominator two
  arr=np.tile(np.array([[2,0,0],[0,2,0],[0,0,2],[1,1,0],[0,1,1],[1,0,1]])[split][:,:,j].ravel(),len(F))
  attr('bary2_'+str(j),'CORNER',arr)
 ids=np.array([sv[list(p.vertices[:])] for p in src.polygons])
 for j in range(3):attr('parent_v'+str(j),'FACE',np.repeat(ids[:,j],4))
 for j in range(len(P)):
  old=sv[inv==j]
  if len(old)==1:me.attributes['source_vertex'].data[j].value=int(old[0])
 me.polygons.foreach_set('use_smooth',np.ones(len(tris),dtype=bool))
 assert not me.validate()
 o.data=me
 o['FE_version']='v0.4.2';o['mapping']='source_triangle + parent_v0..2; corner bary2_0..2 divided by 2. source_vertex=-1 where split or ambiguous.'
 bvh=BVHTree.FromPolygons(V.tolist(),tris,all_triangles=True)
 hits=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(tris[i])&set(tris[j])]
 print(o.name,'SELF',hits[:10],flush=True);assert not hits
 print('TRIS',len(tris),'BOUND',V.min(0),V.max(0),flush=True)
for j in targets:
 assert len(objs[j].data.polygons)==91 and objs[j].parent['node_id']==j+1
 refine(objs[j])
sc.render.filepath='//FE_042.png'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'outputs'/'Tu154M_FE_v042.blend'),compress=True)

