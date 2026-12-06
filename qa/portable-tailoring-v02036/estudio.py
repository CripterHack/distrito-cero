"""Add two registered garment views to the native three-character Blender studio."""
import argparse
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools' / 'qa'))
from assemble_cast_studio import aim
from check_cast_studio import actor_signature


def study(base, anchor, name, centre, offset, scale):
    scene = bpy.data.scenes.new(name)
    scene.unit_settings.system = 'METRIC'
    rig, = [obj for obj in anchor.children_recursive if obj.type == 'ARMATURE']
    # The glTF importer makes meshes for custom bone displays in a hidden collection.
    # Linking those objects into a visible collection would put a sphere over the knees.
    controls = {bone.custom_shape for bone in rig.pose.bones if bone.custom_shape}
    for obj in (anchor, *anchor.children_recursive):
        if obj not in controls:
            scene.collection.objects.link(obj)
    scene.frame_set(base.frame_current)
    scene.world = base.world.copy()
    bg = scene.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (.47, .49, .52, 1)
    bg.inputs['Strength'].default_value = .26
    camera = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    scene.collection.objects.link(camera)
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = scale
    camera.location = centre + Vector(offset)
    aim(camera, centre)
    scene.camera = camera
    lamps = [
        ('Luz lateral', (.70, -.13, .67), 38, .42),
        ('Relleno frontal', (-.65, -.94, .32), 12, .95),
        ('Contraluz', (.32, .75, .48), 15, .65),
    ]
    for label, direction, power, width in lamps:
        data = bpy.data.lights.new(label, 'AREA')
        data.energy, data.size, data.shape = power, width, 'DISK'
        obj = bpy.data.objects.new(label, data)
        scene.collection.objects.link(obj)
        obj.location = centre + Vector(direction)
        aim(obj, centre)
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 48
    scene.cycles.use_denoising = False
    scene.render.resolution_x, scene.render.resolution_y = 500, 440
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    return scene


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--verify', nargs=3, type=Path, metavar=('NOMADA','RESIDENTE','AURORA'))
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    base = bpy.context.scene
    rig = bpy.data.objects['Aurora · Entallado']
    anchor = rig
    while anchor.parent:
        anchor = anchor.parent
    def joint(name):
        return rig.matrix_world @ rig.pose.bones[name].head
    # The three joints and all pose samples come from the imported GLB.
    # Derive viewing side from the actual sleeve instead of assuming Blender's handedness.
    shoulder, elbow, knee = [joint(n) for n in ('upperArmL', 'forearmL', 'shinL')]
    side = 1 if elbow.x > anchor.location.x else -1
    focus = (shoulder + elbow) * .5
    upper = study(base, anchor, 'Manga · Aurora', focus,
                  (side*.57, -.92, .11), .52)
    lower = study(base, anchor, 'Rodilla · Aurora', knee,
                  (side*.68, -.86, .06), .47)
    registration = {}
    for name, scene in [('manga', upper), ('rodilla', lower)]:
        registration[name] = dict(frame=scene.frame_current,
            camera=[list(row) for row in scene.camera.matrix_basis],
            widthMetres=scene.camera.data.ortho_scale,
            samples=scene.cycles.samples, resolution=[scene.render.resolution_x, scene.render.resolution_y])
    (out/'camaras.json').write_text(json.dumps(registration, indent=2)+'\n')
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'reparto.blend'), compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(out/'reparto.blend'))
    assert len(bpy.data.scenes) == 3 and all(
        im.packed_file for im in bpy.data.images if im.type == 'IMAGE' and im.source == 'FILE')
    for filename, scene in [('manga', 'Manga · Aurora'), ('rodilla', 'Rodilla · Aurora')]:
        bpy.data.scenes[scene].render.filepath = str(out/(filename+'.png'))
        bpy.ops.render.render(write_still=True, scene=scene)
    if args.verify:
        rigs = sorted((o for o in bpy.context.scene.objects if o.type == 'ARMATURE'),
                      key=lambda o: o.matrix_world.translation.x)
        assert len(rigs) == len(args.verify) == 3
        signatures = [actor_signature(rig) for rig in rigs]
        report = {}
        for expected, path in zip(signatures, args.verify):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
            imported, = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE']
            assert actor_signature(imported) == expected, path
            report[path.name] = expected
        (out/'modelos.json').write_text(json.dumps(report, indent=2, ensure_ascii=False)+'\n')


if __name__ == '__main__':
    main()
