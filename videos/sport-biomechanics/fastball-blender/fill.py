import bpy,bmesh,env,os
env.init(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath('work/master.blend'))
for c in('BATTER','PITCHER','BOWLER'):
    for o in bpy.data.collections[c].objects:
        if o.type=='MESH' and 'restco' in o.data.attributes and 'top' in o.data.materials[0].name:
            bm=bmesh.new(); bm.from_mesh(o.data); n=len(bm.faces)
            ed=[e for e in bm.edges if e.is_boundary and all(abs(v.co.x)<.03 for v in e.verts)]
            loops=[e for e in ed if abs(e.verts[0].co.z-e.verts[1].co.z)<.03 and e.verts[0].co.y<0]
            zs=[v.co.z for e in loops for v in e.verts]; mid=[e for e in loops if min(zs)+.2<e.verts[0].co.z<max(zs)-.06]
            r=bmesh.ops.holes_fill(bm,edges=mid,sides=10); [setattr(f,'smooth',True) for f in r['faces']]
            bmesh.ops.triangulate(bm,faces=r['faces']); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); print('F',c,len(mid),n,len(bm.faces)); bm.to_mesh(o.data); bm.free()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('work/master.blend'))
