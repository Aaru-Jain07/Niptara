import sys,math; A=dict(a.split('=') for a in sys.argv[1:] if '=' in a)
exec(open('/home/claude/film/set.py').read()); exec(open('/home/claude/film/rbx.py').read())
who=A.get('who','rekha'); e=human(who,'idle',0,0,0,float(A.get('ph',.15)),0)
bpy.context.view_layer.update(); arm=[o for o in e.children_recursive if o.type=='ARMATURE'][0]; S.frame_set(1); bpy.context.view_layer.update()
hb=arm.pose.bones['Bip01 Head']; hp=arm.matrix_world@hb.head; print('head',hp)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=lin('#e9dcc4'); w.node_tree.nodes['Background'].inputs[1].default_value=.55
def al(loc,tgt,en,sz,c=(1,1,1)):
    L=bpy.data.lights.new('l','AREA'); L.energy=en; L.size=sz; L.color=c; o=bpy.data.objects.new('l',L); COL.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
T=(hp.x,hp.y,hp.z+.02); al((hp.x-1.1,hp.y-1.4,hp.z+.6),T,220,1.0,(1,.92,.82)); al((hp.x+1.3,hp.y-.9,hp.z+.1),T,45,1.5,(.9,.95,1)); al((hp.x+.3,hp.y+1.2,hp.z+.5),T,90,.6,(1,.9,.8))
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); COL.objects.link(co); S.camera=co; cam.lens=105; co.location=(hp.x+.32,hp.y-1.5,hp.z+.03); co.rotation_euler=(Vector(T)-Vector(co.location)+Vector((0,0,-.06))).to_track_quat('-Z','Y').to_euler()
cam.dof.use_dof=True; cam.dof.focus_distance=(Vector(T)-co.location).length; cam.dof.aperture_fstop=2.8
S.render.engine='CYCLES'; c=S.cycles; c.samples=int(A.get('spp',64)); c.use_denoising=True; S.render.resolution_x=S.render.resolution_y=int(A.get('w',512))
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=92
S.render.filepath='/home/claude/film/o2/p_'+who+'.jpg'; bpy.ops.render.render(write_still=True)
