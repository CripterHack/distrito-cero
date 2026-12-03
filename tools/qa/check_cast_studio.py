"""Compare a reopened Blender cast against clean glTF imports, including the groom and its textures."""
from array import array
import argparse
from hashlib import sha256
import json
from pathlib import Path
from struct import pack
import sys

import bpy


def mesh_signature(obj):
    mesh = obj.data
    geometry = sha256()
    for collection, field, kind, count in (
        (mesh.vertices, 'co', 'f', 3),
        (mesh.loops, 'vertex_index', 'i', 1),
        (mesh.polygons, 'loop_total', 'i', 1),
        (mesh.polygons, 'material_index', 'i', 1),
        (mesh.corner_normals, 'vector', 'f', 3),
        *((uv.uv, 'vector', 'f', 2) for uv in mesh.uv_layers),
    ):
        values = array(kind, [0]) * (len(collection) * count)
        collection.foreach_get(field, values)
        geometry.update(values)
    # A vertex-group index refers to its object's ordered group names.
    geometry.update(json.dumps([group.name for group in obj.vertex_groups]).encode())
    for vertex in mesh.vertices:
        geometry.update(pack('<I', len(vertex.groups)))
        for group in vertex.groups:
            geometry.update(pack('<If', group.group, group.weight))
    geometry.update(json.dumps([list(row) for row in obj.matrix_local]).encode())
    materials = []
    for material in mesh.materials:
        images = [node.image for node in material.node_tree.nodes if node.type == 'TEX_IMAGE' and node.image]
        materials.append(sorted(sha256(image.packed_file.data).hexdigest() for image in images))
    mesh.calc_loop_triangles()
    return geometry.hexdigest(), len(mesh.vertices), len(mesh.loop_triangles), materials


def actor_signature(rig):
    meshes = sorted(mesh_signature(obj) for obj in rig.children_recursive if obj.type == 'MESH')
    bones = list(rig.data.bones)
    actions = sorted(track.name for track in rig.animation_data.nla_tracks)
    if len(bones) != 49:
        raise ValueError(f'{rig.name} has {len(bones)} bones')
    return {
        'geometryAndTexturesSha256': sha256(json.dumps(meshes).encode()).hexdigest(),
        'meshObjects': len(meshes),
        'vertices': sum(mesh[1] for mesh in meshes),
        'triangles': sum(mesh[2] for mesh in meshes),
        'bones': len(bones),
        'actions': actions,
    }


def rounded(vector):
    return [round(value, 6) for value in vector]


def camera_signature(scene, rig):
    bpy.context.window.scene = scene
    first = scene.frame_start
    quarter = (scene.frame_end - first + 1) // 4
    offsets = []
    for index in range(5):
        scene.frame_set(first + quarter * index)
        graph = scene.view_layers[0].depsgraph
        graph.update()
        camera = scene.camera.evaluated_get(graph)
        if index == 0:
            posed = rig.evaluated_get(graph)
            head = posed.matrix_world @ posed.pose.bones['head'].head
            rotation = rounded(camera.matrix_world.to_euler())
        offsets.append(rounded(camera.matrix_world.translation - head))
    if len(set(tuple(point) for point in offsets[:4])) != 4 or max(abs(a-b) for a,b in zip(offsets[0], offsets[-1])) > .00001:
        raise ValueError(f'{scene.name}: the 360-degree orbit does not return to the registered camera')
    scene.frame_set(first)
    lights = sorted((rounded(o.location - head), o.data.energy, o.data.size) for o in scene.objects if o.type == 'LIGHT')
    return dict(orbitOffsetsFromHead=offsets, rotationAtStart=rotation, lensMm=camera.data.lens,
                sensorHeightMm=camera.data.sensor_height, lights=lights,
                firstFrame=first, lastFrame=scene.frame_end, fps=scene.render.fps, samples=scene.cycles.samples,
                resolution=[scene.render.resolution_x, scene.render.resolution_y])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('nomada', 'residente', 'aurora'):
        parser.add_argument(key, type=Path)
    parser.add_argument('report', type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    base = bpy.context.scene
    if any(scene.frame_current != 1 for scene in bpy.data.scenes):
        raise ValueError('A saved camera or the full cast does not open on frame 1')
    saved, framing = {}, {}
    for label in ('Nómada', 'Residente', 'Aurora'):
        crown = bpy.data.scenes['Coronilla · ' + label]
        rig, = [obj for obj in crown.objects if obj.type == 'ARMATURE']
        saved[label] = actor_signature(rig)
        for scene in (crown, bpy.data.scenes.get('Retrato · ' + label)):
            if scene:
                for obj in scene.objects:
                    if obj.type in ('ARMATURE', 'MESH') and base.objects.get(obj.name) != obj:
                        raise ValueError(f'{scene.name}: {obj.name} is detached from the shared cast')
        framing[label] = camera_signature(crown, rig)
    images = [img for img in bpy.data.images if img.type == 'IMAGE' and img.source == 'FILE']
    if any(not img.packed_file for img in images):
        raise ValueError('The studio contains external image references')
    result = {'sceneCount': len(bpy.data.scenes), 'packedImages': len(images), 'cameraAndLights': framing, 'actors': {}}
    for label, path in zip(saved, (args.nomada, args.residente, args.aurora)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
        rig, = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE']
        original = actor_signature(rig)
        if original != saved[label]:
            raise ValueError(f'{label}: reopened studio differs from {path.name}: {saved[label]} versus {original}')
        result['actors'][label] = dict(glbSha256=sha256(path.read_bytes()).hexdigest(), **original)
    args.report.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(f'Verified {len(saved)} GLB imports in {result["sceneCount"]} scenes, {result["packedImages"]} packed images')


if __name__ == '__main__':
    main()
