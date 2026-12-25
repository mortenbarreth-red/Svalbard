"""Felles verktøy for Svalbard-sprites: materialer, primitiver, kamera og rendering.

Konvensjon: 1 Blender-enhet = 1 rute. Rute-sentrum på bakkenivå = verdens (0,0,0).
Spillets akser: +c = +x, +r = -y. Kameraet ser fra (+x, -y, +z), så synlige
sideflater vender mot +x og -y, akkurat som spillets rutenett.
"""
import bpy, math, os, json, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

SNOW = True         # vinterversjon (snø på tak osv.)
PPT = 116            # piksler for én rutes diamantbredde i renderen (2 x TILE_W=58)
PPU = PPT / math.sqrt(2)   # piksler per verdensenhet i kameraplanet

# ---------------------------------------------------------------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 40
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'AgX'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.compression = 60
    _world(sc)
    _sun(sc)
    global MATS
    MATS = {}
    return sc

def _world(sc):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.55, 0.68, 0.85, 1)
    bg.inputs[1].default_value = 0.9

def _sun(sc):
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), math.radians(10), math.radians(-35)))
    sun = bpy.context.object
    sun.data.energy = 3.5; sun.data.color = (1.0, 0.92, 0.82); sun.data.angle = math.radians(3)

# ---------------------------------------------------------------- materials
MATS = {}
PALETTE = {
    'snow': (0.78, 0.84, 0.92), 'snow_bright': (0.86, 0.90, 0.96),
    'wood': (0.42, 0.22, 0.12), 'wood_dark': (0.25, 0.13, 0.07), 'wood_grey': (0.36, 0.31, 0.26),
    'plank': (0.55, 0.40, 0.25),
    'roof': (0.18, 0.20, 0.24), 'red': (0.62, 0.10, 0.08), 'yellow': (0.80, 0.55, 0.10),
    'green_house': (0.20, 0.38, 0.30), 'blue_house': (0.18, 0.30, 0.48),
    'fur_w': (0.95, 0.88, 0.70), 'black': (0.03, 0.03, 0.03),
    'parka': (0.75, 0.35, 0.05), 'pants': (0.12, 0.14, 0.18), 'skin': (0.85, 0.62, 0.48),
    'fur_trim': (0.55, 0.45, 0.35),
    'deer': (0.32, 0.22, 0.14), 'deer_l': (0.85, 0.80, 0.72), 'antler': (0.70, 0.62, 0.48),
    'rock': (0.35, 0.36, 0.38), 'rock_dark': (0.24, 0.25, 0.27), 'rock_brown': (0.36, 0.30, 0.25),
    'tundra': (0.36, 0.28, 0.17), 'tundra_green': (0.30, 0.34, 0.14), 'moss': (0.40, 0.45, 0.14),
    'lichen': (0.55, 0.50, 0.30),
    'water': (0.04, 0.16, 0.26), 'water_dark': (0.02, 0.08, 0.15), 'ice': (0.80, 0.88, 0.95),
    'metal': (0.55, 0.57, 0.60), 'metal_dark': (0.20, 0.21, 0.23), 'steel_blue': (0.28, 0.36, 0.44),
    'panel': (0.04, 0.07, 0.18), 'white': (0.90, 0.90, 0.88), 'coal': (0.03, 0.03, 0.035),
    'rope': (0.60, 0.50, 0.32), 'canvas': (0.82, 0.78, 0.66), 'hull_red': (0.55, 0.08, 0.06),
    'hull_blue': (0.08, 0.16, 0.32), 'battery_green': (0.25, 0.45, 0.22), 'hazard': (0.90, 0.70, 0.05),
    'parka_guard': (0.20, 0.27, 0.22), 'meat': (0.45, 0.09, 0.07), 'gun_metal': (0.10, 0.10, 0.11),
    'ice_block': (0.70, 0.86, 0.97), 'ice_river': (0.48, 0.66, 0.80), 'bucket': (0.40, 0.25, 0.13),
}

def M(name):
    if name in MATS: return MATS[name]
    if name == 'window':
        m = bpy.data.materials.new('window'); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (1.0, 0.75, 0.35, 1)
        b.inputs["Emission Color"].default_value = (1.0, 0.7, 0.3, 1)
        b.inputs["Emission Strength"].default_value = 1.5
        MATS[name] = m; return m
    rgb = PALETTE[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    rough = {'water': 0.12, 'water_dark': 0.12, 'ice': 0.35, 'ice_block': 0.08, 'ice_river': 0.15, 'panel': 0.15, 'metal': 0.35,
             'metal_dark': 0.4, 'steel_blue': 0.4}.get(name, 0.85)
    b.inputs["Roughness"].default_value = rough
    if name in ('metal', 'metal_dark', 'steel_blue'):
        b.inputs["Metallic"].default_value = 0.6
    MATS[name] = m
    return m

# ---------------------------------------------------------------- primitives
def _finish(o, m, bevel, parent):
    o.data.materials.append(M(m) if isinstance(m, str) else m)
    for p in o.data.polygons: p.use_smooth = False
    if bevel:
        mod = o.modifiers.new("b", 'BEVEL'); mod.width = bevel; mod.segments = 1
    if parent: o.parent = parent
    return o

def box(loc, size, m, rot=(0, 0, 0), bevel=0.02, parent=None):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.scale = (size[0]/2, size[1]/2, size[2]/2)
    bpy.ops.object.transform_apply(scale=True)
    return _finish(o, m, bevel, parent)

def ell(loc, size, m, rot=(0, 0, 0), sub=1, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = (size[0]/2, size[1]/2, size[2]/2)
    bpy.ops.object.transform_apply(scale=True)
    return _finish(o, m, 0, parent)

def cyl(loc, r, d, m, rot=(0, 0, 0), v=6, r2=None, parent=None, bevel=0):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r, radius2=r2, depth=d, location=loc, rotation=rot)
    return _finish(bpy.context.object, m, bevel, parent)

def mesh(name, verts, faces, m, parent=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return _finish(o, m, 0, parent)

def group(name, loc=(0, 0, 0), rotz=0, scale=1.0):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    e.location = loc; e.rotation_euler = (0, 0, rotz); e.scale = (scale, scale, scale)
    return e

def gable_roof(parent, w, d, wall_h, ridge_h, wall_m, roof_m, snow=None, overhang=0.12, thick=0.08):
    """Saltak langs x-aksen: vegger w x d, mønehøyde ridge_h over veggtopp."""
    if snow is None: snow = SNOW
    hw, hd = w/2, d/2
    verts = [(-hw, -hd, wall_h), (-hw, hd, wall_h), (-hw, 0, wall_h+ridge_h),
             (hw, -hd, wall_h), (hw, hd, wall_h), (hw, 0, wall_h+ridge_h)]
    mesh('gable', verts, [(0, 2, 1), (3, 4, 5)], wall_m, parent)
    ang = math.atan2(ridge_h, hd)
    L = math.hypot(ridge_h, hd) + overhang
    for sgn in (-1, 1):
        dy, dz = sgn*math.cos(ang), -math.sin(ang)       # nedover langs takflaten
        ny, nz = sgn*math.sin(ang), math.cos(ang)        # normal ut av taket
        cy = dy*L/2 + ny*thick/2; cz = wall_h + ridge_h + dz*L/2 + nz*thick/2
        box((0, cy, cz), (w + 2*overhang, L, thick), roof_m, rot=(-sgn*ang, 0, 0), parent=parent)
        if snow:
            box((0, cy + ny*thick*0.8, cz + nz*thick*0.8), (w + 2*overhang - 0.04, L - 0.06, thick*0.7),
                'snow_bright', rot=(-sgn*ang, 0, 0), parent=parent)

def shadow_catcher(size=2.2, z=0.0):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    p = bpy.context.object; p.is_shadow_catcher = True
    return p

# ---------------------------------------------------------------- render
def _camera(W, H, target_z):
    sc = bpy.context.scene
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    cam.rotation_euler = (math.radians(60), 0, math.radians(45))
    cam.data.type = 'ORTHO'
    cam.data.sensor_fit = 'HORIZONTAL'
    cam.data.ortho_scale = W / (PPT / math.sqrt(2))
    cam.data.clip_end = 100
    cam.location = Vector((0, 0, target_z)) + cam.rotation_euler.to_matrix() @ Vector((0, 0, 30))
    sc.camera = cam
    sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.resolution_percentage = 100
    bpy.context.view_layer.update()
    p = world_to_camera_view(sc, cam, Vector((0, 0, 0)))
    return p.x * W, (1 - p.y) * H

def _render_raw(path, W, H, target_z):
    """Rendrer uten beskjæring. Returnerer (bilde, ax, ay)."""
    from PIL import Image
    import numpy as np
    ax, ay = _camera(W, H, target_z)
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    a = np.array(Image.open(path).convert('RGBA'))
    a[a[:, :, 3] < 10] = 0                         # fjern støy fra skyggefangeren
    return Image.fromarray(a), ax, ay

def _bbox(im, W, H, path):
    bbox = im.getchannel('A').getbbox() or (0, 0, W, H)
    l, t, r, b = bbox
    l, t = max(0, l-1), max(0, t-1); r, b = min(W, r+1), min(H, b+1)
    if l <= 0 or t <= 0 or r >= W or b >= H:
        print("ADVARSEL: sprite treffer kanten av renderen", path)
    return l, t, r, b

def render(path, W=260, H=320, target_z=0.35):
    """Rendrer scenen til path. Returnerer metadata med anker for rute-sentrum (0,0,0)."""
    im, ax, ay = _render_raw(path, W, H, target_z)
    l, t, r, b = _bbox(im, W, H, path)
    im.crop((l, t, r, b)).save(path)
    return {'ppt': PPT, 'ax': round(ax - l, 2), 'ay': round(ay - t, 2), '_l': l, '_t': t, '_w': r-l, '_h': b-t}

def render_strip(path, build, n, W, H, target_z, catcher=True, samples=24):
    """Rendrer n bilder av build(t), t i [0,1), med felles utsnitt, satt sammen vannrett."""
    from PIL import Image
    frames = []
    for i in range(n):
        reset(); bpy.context.scene.cycles.samples = samples; build(i / n)
        if catcher: shadow_catcher()
        im, ax, ay = _render_raw(path, W, H, target_z)
        frames.append(im)
    boxes = [_bbox(f, W, H, path) for f in frames]
    l = min(b[0] for b in boxes); t = min(b[1] for b in boxes)
    r = max(b[2] for b in boxes); bt = max(b[3] for b in boxes)
    fw, fh = r - l, bt - t
    strip = Image.new('RGBA', (fw * n, fh))
    for i, f in enumerate(frames):
        strip.paste(f.crop((l, t, r, bt)), (i * fw, 0))
    strip.save(path)
    return {'ppt': PPT, 'ax': round(ax - l, 2), 'ay': round(ay - t, 2), 'fw': fw, 'n': n}

def glow_pass(path, W=260, H=320, target_z=0.35, meta=None):
    """Andre render: bare vinduer (emisjon), alt annet holdout. Til polarnatt-lys."""
    hold = bpy.data.materials.new('hold'); hold.use_nodes = True
    nt = hold.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); h = nt.nodes.new('ShaderNodeHoldout')
    nt.links.new(h.outputs[0], out.inputs['Surface'])
    em = bpy.data.materials.new('emit'); em.use_nodes = True
    nt = em.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (1.0, 0.68, 0.28, 1); e.inputs['Strength'].default_value = 4.0
    nt.links.new(e.outputs[0], out.inputs['Surface'])
    found = False
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        if o.is_shadow_catcher:
            o.hide_render = True; continue
        is_win = any(s.material and s.material.name.startswith('window') for s in o.material_slots)
        found |= is_win
        for s in o.material_slots: s.material = em if is_win else hold
    if not found: return None
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    from PIL import Image
    im = Image.open(path).convert('RGBA')
    # beskjær med samme utsnitt som hovedbildet
    l = round(meta['_l']); t = round(meta['_t'])
    im = im.crop((l, t, l + meta['_w'], t + meta['_h']))
    im.save(path)
    return True
