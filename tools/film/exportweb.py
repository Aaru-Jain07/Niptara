# For each place: the camera, the sun and a depth image matched to the path-traced still, for the live 3D layer.
import sys,json; M_=[a for a in sys.argv if a.startswith('m=')][0]
sys.argv=['x',M_,'clip=1','render=0','w=1600','spp=1']
exec(open('/home/claude/film/scene2.py').read())
OUT='/home/claude/film/web/'
bpy.context.view_layer.update()
mw=co.matrix_world
def b2t(v): return [v[0],v[2],-v[1]]
cam_pos=b2t(mw.translation); fwd=mw.to_quaternion()@Vector((0,0,-1)); up=mw.to_quaternion()@Vector((0,1,0))
sk=SK; el=math.radians(sk['el']); rot=math.radians(sk['rot'])
sun=[math.cos(el)*math.sin(rot),math.sin(el),math.cos(el)*math.cos(rot)]   # approximate, three.js axes
json.dump({'m':M,'pos':cam_pos,'fwd':b2t(fwd),'up':b2t(up),'lens':cam.lens,'sensor':cam.sensor_width,'shift':[cam.shift_x,cam.shift_y],'W':1600,'H':900,'sun':sun,'el':sk['el'],'place':PLACE},open(OUT+'cam_'+M+'.json','w'))
# depth: every surface emits its distance along the view axis, /120 m, into a 16-bit grey image
dm=bpy.data.materials.new('depth'); dm.use_nodes=True; nt=dm.node_tree; [nt.nodes.remove(n) for n in list(nt.nodes)]
cd=nt.nodes.new('ShaderNodeCameraData'); dv=nt.nodes.new('ShaderNodeMath'); dv.operation='DIVIDE'; dv.inputs[1].default_value=120
em=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(cd.outputs['View Z Depth'],dv.inputs[0]); nt.links.new(dv.outputs[0],em.inputs['Color']); nt.links.new(em.outputs[0],o.inputs['Surface'])
bpy.context.view_layer.material_override=dm
w=bpy.data.worlds.new('blk'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=0
c.samples=1; c.use_denoising=False; c.use_adaptive_sampling=False; S.render.filter_size=.01; c.max_bounces=0
S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.view_settings.exposure=0; S.render.use_motion_blur=False
for ob in bpy.data.objects:
    if ob.type=='LIGHT': ob.hide_render=True
S.render.resolution_x=800; S.render.resolution_y=450
S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='BW'; S.render.image_settings.color_depth='16'
S.render.filepath=OUT+'depth_'+M+'.png'; bpy.ops.render.render(write_still=True); print('ok',M)
