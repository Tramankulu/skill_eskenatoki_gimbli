# Render the EXPORTED GLB (not the original Blender mesh or a concept image).
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
root=Path(sys.argv[sys.argv.index('--')+1]);bpy.ops.wm.read_factory_settings(use_empty=True)
cfg=json.loads((root/'source/scene.json').read_text());bpy.ops.import_scene.gltf(filepath=str(root/'assets'/(cfg['slug']+'.glb')))
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.use_denoising=False;sc.render.threads_mode='FIXED';sc.render.threads=8
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0
sc.world=bpy.data.worlds.new('Painted sky');sc.world.use_nodes=True;wn=sc.world.node_tree.nodes;env=wn.new('ShaderNodeTexEnvironment');env.image=bpy.data.images.load(str(root/'assets/textures/sky.png'));sc.world.node_tree.links.new(env.outputs[0],wn.get('Background').inputs[0]);wn.get('Background').inputs[1].default_value=1
def render(n,pos,target,lens,ortho=None):
 bpy.ops.object.camera_add(location=pos);o=bpy.context.object;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=lens;o.data.clip_end=350
 if ortho is not None:o.data.type="ORTHO";o.data.ortho_scale=ortho
 sc.camera=o;sc.render.resolution_x=1440;sc.render.resolution_y=810;sc.render.resolution_percentage=100;sc.render.filepath=str(root/'preview'/n);bpy.ops.render.render(write_still=True)
for c in cfg['cameras']:render('GLB_'+c['id']+'.png',c['pos'],c['target'],c['lens'])
if 'overview' in cfg:
 o=cfg['overview'];render('GLB_overview.png',o['pos'],o['target'],35,o['scale'])
print('Imported visual GLB rendered successfully')
