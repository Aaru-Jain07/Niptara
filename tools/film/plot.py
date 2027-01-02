# One place of the story as a model plot: the Blender set without sky or camera, cut to a tidy plot and saved for the tabletop model.
import sys; M_=[a for a in sys.argv if a.startswith('m=')][0]
sys.argv=['x',M_,'clip=1','render=0','w=1280','spp=1']
exec(open('/home/claude/film/scene2.py').read())
import bmesh
X0,X1,Y0,Y1=-24,24,-12.5,14
for o in list(bpy.data.objects):
    if o.type in('CAMERA','LIGHT') and not o.name.startswith('flood'): bpy.data.objects.remove(o,do_unlink=True)
bpy.context.view_layer.update()
tot=0
for o in list(bpy.data.objects):
    if o.type!='MESH': continue
    bb=[o.matrix_world@Vector(c) for c in o.bound_box]; xs=[v.x for v in bb]; ys=[v.y for v in bb]
    if max(xs)<X0 or min(xs)>X1 or max(ys)<Y0 or min(ys)>Y1: bpy.data.objects.remove(o,do_unlink=True); continue
    if o.data.users>1 or o.parent or o.modifiers or any(m.type=='ARMATURE' for m in o.modifiers): tot+=len(o.data.polygons); continue
    if min(xs)<X0 or max(xs)>X1 or min(ys)<Y0 or max(ys)>Y1:
        bm=bmesh.new(); bm.from_mesh(o.data); mw=o.matrix_world; inv=mw.inverted()
        for co_,no in(((X0,0,0),(-1,0,0)),((X1,0,0),(1,0,0)),((0,Y0,0),(0,-1,0)),((0,Y1,0),(0,1,0))):
            p=inv@Vector(co_); n=(inv.to_3x3().transposed().inverted()@Vector(no)).normalized()
            g=bm.verts[:]+bm.edges[:]+bm.faces[:]; bmesh.ops.bisect_plane(bm,geom=g,plane_co=p,plane_no=n,clear_outer=True)
        bm.to_mesh(o.data); bm.free()
    tot+=len(o.data.polygons)
print('PLOT',PLACE,M,'objects',len(bpy.data.objects),'polys',tot,flush=True)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/film/plots/'+M+'.blend',compress=True)
