"""Models for Balapan di Heliport, exported to models/heliport.glb.

Reuses the helpers from kamar_models.py (box, cyl, sph, rod, slab, finish; colours in material names).
Frame: X = across (u), -Y = forward (v), Z = up, metres. In three.js that is x, y-up, +z forward.
Objects: vitara, wheel, pj_base, pj_beam, pj_crank, heli, heli_rotor, heli_tail, tree_rubber, tree_palm,
bush, house, flag, crowd.
"""
import bpy, math, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'kamar_models.py')).read()
exec(src[:src.index("WOOD, WOOD_D, WOOD_L")])        # helpers only
OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/heliport.glb'

RED, RED_D, BLK, CHROME, GLASS = '#c8141e', '#8e0d14', '#1b1b1b', '#c9cdd2', '#1d2a3a'

# ---------------- red 90s 5-door Vitara, 4.1 m long, wheels separate ----------------
box(-.88, .88, -1.98, 1.98, .42, 1.06, RED, .12)                       # lower body
box(-.86, .86, .95, 2.02, .95, 1.14, RED, .1)                          # bonnet
box(-.8, .8, -1.96, .98, 1.06, 1.7, GLASS, .07)                        # glasshouse
box(-.83, .83, -2.0, .86, 1.66, 1.8, RED, .09)                         # roof
for u in (-.815, .815):                                                 # pillars and the door frames over the glass
    for v0, v1 in ((.82, .98), (-.05, .05), (-1.0, -.9), (-1.96, -1.84)):
        box(u - .02, u + .02, v0, v1, 1.06, 1.7, RED, .01)
box(-.9, .9, -2.06, 2.06, .34, .58, BLK, .06)                          # cladding
def arch(u, v, z, R, r, col):
    """Upper half of a torus around a wheel: a smooth wheel-arch flare."""
    import bmesh
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=40, minor_segments=10, location=(u, -v, z), rotation=(0, math.pi / 2, 0))
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[x for x in bm.verts if x.co.z < -.02], context='VERTS')
    bm.to_mesh(o.data); bm.free()
    o.scale = (1.6, 1, 1)                     # wider than it is round, like a real flare
    return _fin(o, col, 0, 0, smooth=True)
for v in (-1.3, 1.3):                                                   # wheel-arch flares
    for u in (-.91, .91):
        arch(u, v, .42, .5, .07, BLK)
box(-.92, .92, 1.98, 2.16, .32, .62, BLK, .08)                         # front bumper
box(-.92, .92, -2.16, -1.98, .32, .6, BLK, .08)                        # rear bumper
box(-.5, .5, 2.02, 2.06, .7, .95, '#222', .02)                         # grille
for z in (.76, .82, .88):
    box(-.48, .48, 2.05, 2.07, z, z + .025, CHROME, 0)
for u in (-.66, .66):
    box(u - .16, u + .16, 2.0, 2.06, .78, .96, '#fff7d0', .03, glow=1.5)  # headlights
    box(u - .1, u + .1, -2.03, -1.99, .78, 1.0, '#ff2a2a', .02, glow=.8) # tail lights
for v in (-.95, .02, .9):                                               # door cut lines and handles
    for u in (-.885, .885):
        box(u - .004, u + .004, v - .006, v + .006, .5, 1.05, '#5a0a0e', 0)
for v in (-.45, .55):
    for u in (-.89, .89):
        box(u - .012, u + .012, v - .1, v + .1, .92, .96, BLK, 0)
for u in (-.9, .9):                                                     # mirrors
    box(u - .08 if u > 0 else u - .04, u + .04 if u > 0 else u + .08, .88, 1.02, 1.08, 1.22, BLK, .03)
for u in (-.6, .6):                                                     # roof rails
    box(u - .03, u + .03, -1.8, .6, 1.8, 1.86, BLK, .01)
bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=.4, depth=.26, location=(0, 2.25, 1.05), rotation=(math.pi / 2, 0, 0))
_fin(bpy.context.object, BLK, 0, .06)                                   # spare wheel
bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=.3, depth=.28, location=(0, 2.27, 1.05), rotation=(math.pi / 2, 0, 0))
_fin(bpy.context.object, RED, 0, .03)                                   # its cover
for u in (-.55, .55):                                                   # mud flaps
    box(u - .14, u + .14, -1.82, -1.78, .14, .42, BLK, .01)
finish('vitara')

# wheel: tyre with a silver five-spoke rim, axle along X, centred at the origin
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.38, depth=.27, rotation=(0, math.pi / 2, 0))
_fin(bpy.context.object, '#202020', 0, .07)
bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=.24, depth=.29, rotation=(0, math.pi / 2, 0))
_fin(bpy.context.object, CHROME, 0, .02)
for k in range(5):
    a = k / 5 * math.tau
    bpy.ops.mesh.primitive_cube_add(size=1, location=(.15, 0, 0), rotation=(a, 0, 0))
    o = bpy.context.object; o.scale = (.03, .05, .4); _fin(o, '#8a9098', 0, 0)
finish('wheel')

# ---------------- Caltex-style pump jack: static frame, walking beam and crank animate ----------------
box(-1.2, 1.2, -4.2, 3.4, 0, .35, '#7a7a7a', .04)                       # skid base
for u in (-.55, .55):
    rod((u, -.4, .35), (0, 0, 4.2), .12, '#2f5fa8')                     # samson post A-frame
    rod((u, .6, .35), (0, 0, 4.2), .12, '#2f5fa8')
box(-.5, .5, -3.4, -2.2, .35, 1.6, '#2f5fa8', .06)                     # gearbox
rod((0, 3.0, 0), (0, 3.0, .35), .12, '#555')
cyl(0, 3.1, 0, .25, .25, '#888', seg=16)                                 # wellhead
finish('pj_base')
box(-.2, .2, -3.6, 3.4, -.25, .25, '#2f5fa8', .05)                      # walking beam, pivot at the origin
box(-.3, .3, 3.3, 3.9, -.9, .5, '#e2c44c', .1)                          # horse head
rod((0, 3.85, -.9), (0, 3.85, -4.0), .03, '#333')                       # bridle cable
box(-.25, .25, -3.7, -3.4, -1.6, .1, '#2f5fa8', .04)                    # pitman arm hanger
finish('pj_beam')
for u in (-.65, .65):
    box(u - .08, u + .08, -1.0, 1.0, -.35, .35, '#c8302a', .06)         # crank weights, axle at the origin
cyl(0, 0, -.7, .7, .12, '#555', axis='X', seg=16)
finish('pj_crank')

# ---------------- helicopter on the pad (rotor and tail rotor separate) ----------------
sph(0, .2, 1.75, 1.0, '#f4f0e2', sc=(1.15, 2.0, 1.0))                   # cabin
sph(0, 1.35, 1.85, .85, GLASS, sc=(1.05, 1.1, .8))                      # nose glass
box(-1.15, 1.15, -.8, 1.0, 1.15, 1.45, '#2f5fa8', .1)                   # blue band
rod((0, -1.2, 2.0), (0, -6.6, 2.35), .32, '#f4f0e2')                     # tail boom
box(-.06, .06, -7.0, -6.3, 2.2, 3.6, '#2f5fa8', .05)                    # fin
box(-1.0, 1.0, -6.6, -6.2, 2.25, 2.35, '#2f5fa8', .03)                   # stabiliser
box(-.35, .35, -.9, .5, 2.6, 3.1, '#d8d4c8', .15)                        # engine cowl
rod((0, -.2, 3.1), (0, -.2, 3.5), .1, '#333')                            # mast
for u in (-1.05, 1.05):
    rod((u, -1.6, .18), (u, 1.9, .18), .06, '#333')                     # skids
    rod((u, -.9, .18), (u * .7, -.7, 1.0), .05, '#333')
    rod((u, 1.0, .18), (u * .7, .9, 1.0), .05, '#333')
finish('heli')
for k in range(2):
    a = k * math.pi / 2
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0), rotation=(0, 0, a))
    o = bpy.context.object; o.scale = (11.5, .32, .05); _fin(o, '#2a2a2a', 0, .01)
cyl(0, 0, -.12, .12, .3, '#444', seg=16)
finish('heli_rotor')
for k in range(2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0), rotation=(k * math.pi / 2, 0, 0))
    o = bpy.context.object; o.scale = (.04, 1.6, .14); _fin(o, '#2a2a2a', 0, 0)
finish('heli_tail')

# ---------------- vegetation, houses and trackside ----------------
rod((0, 0, 0), (.3, .2, 5.5), .32, '#6b4a2b')                            # rubber tree trunk
rod((.2, .1, 3.6), (1.6, .8, 5.2), .14, '#6b4a2b')
rod((.2, .1, 4.0), (-1.4, -.6, 5.6), .14, '#6b4a2b')
for (x, y, z, r, c) in ((.3, .2, 6.4, 2.2, '#3f7a2c'), (1.8, .9, 5.8, 1.7, '#4a8a32'), (-1.5, -.7, 6.1, 1.8, '#367026'), (.4, -1.2, 5.6, 1.5, '#4a8a32'), (-.3, 1.4, 6.9, 1.5, '#3f7a2c')):
    sph(x, y, z, r, c, sc=(1, 1, .75), seg=12)
finish('tree_rubber')
pts = [(0, 0, 0), (.25, 0, 2.5), (.7, 0, 5.0), (1.3, 0, 7.2)]
for a, b in zip(pts, pts[1:]):
    rod(a, b, .2, '#8a6a48', seg=10)
for k in range(9):
    a = k / 9 * math.tau
    tip = (1.3 + math.cos(a) * 3.0, math.sin(a) * 3.0, 6.0)
    sph((1.3 + tip[0]) / 2, tip[1] / 2, 6.9, 1.6, '#4f9a3a' if k % 2 else '#3f8a2c', sc=(1, .28, .08), rot=(0, -.45, a), seg=10)
finish('tree_palm')
for (x, y, z, r) in ((0, 0, .6, .9), (.7, .3, .5, .7), (-.6, .2, .45, .65), (.1, -.6, .5, .7)):
    sph(x, y, z, r, '#4a7a2a', sc=(1, 1, .8), seg=10)
finish('bush')
box(-4, 4, -3, 3, 0, .5, '#d8d4c8', .03)                                 # camp house: plinth
box(-3.8, 3.8, -2.8, 2.8, .5, 3.2, '#f4f0e2', .04)                       # walls
for u in (-2.4, -.8, .8, 2.4):
    box(u - .5, u + .5, 2.8, 2.86, 1.3, 2.4, '#2a3a4a', .02)             # windows
box(-.45, .45, 2.8, 2.88, .5, 2.4, '#7a4a2a', .02)                       # door
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=6.2, radius2=0, depth=2.2, location=(0, 0, 4.3), rotation=(0, 0, math.pi / 4))
o = bpy.context.object; o.scale = (1.0, .78, 1); _fin(o, '#b3301e', 0, .05)  # hip roof
box(-4.2, 4.2, 2.8, 4.2, 3.0, 3.12, '#d8d4c8', .03)                      # porch roof
for u in (-3.9, 3.9):
    box(u - .1, u + .1, 4.0, 4.2, .5, 3.0, '#f4f0e2', .02)
finish('house')
rod((0, 0, 0), (0, 0, 7), .06, '#dddddd', seg=10)                        # checkered flag
for i in range(6):
    for j in range(4):
        box(.05 + i * .28, .05 + i * .28 + .28, -.01, .01, 6.85 - j * .28 - .28, 6.85 - j * .28, '#111111' if (i + j) % 2 else '#ffffff', 0)
finish('flag')
SHIRT = ['#c8302a', '#2f5fa8', '#e2c44c', '#2f8f45', '#f4f0e2', '#8a4fb3', '#e08a2e']
for i in range(12):                                                       # a small crowd behind the barrier
    u = (i % 6) * .75 - 1.9 + (i // 6) * .35
    v = -(i // 6) * .9
    rod((u, v, 0), (u, v, .9), .13, '#3a3a3a', seg=8)
    rod((u, v, .9), (u, v, 1.45), .22, SHIRT[i % 7], seg=10)
    sph(u, v, 1.68, .17, '#b07a4a', seg=12)
    if i % 3 == 0:
        rod((u + .2, v, 1.4), (u + .35, v, 1.95), .05, '#b07a4a', seg=6)   # someone waving
finish('crowd')

bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_apply=True, export_yup=True,
                          export_materials='EXPORT', export_normals=True, export_texcoords=False)
print('EXPORTED', OUT)
