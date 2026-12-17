"""Models for Balapan di Heliport, exported to models/heliport.glb.

Reuses the helpers from kamar_models.py (box, cyl, sph, rod, slab, finish; colours in material names).
Frame: X = across (u), -Y = forward (v), Z = up, metres. In three.js that is x, y-up, +z forward.
Objects: vitara, timor, kijang, wheel, pj_base, pj_beam, pj_crank, heli, heli_rotor, heli_tail, tree_rubber, tree_palm,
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

def side(pts, u0, u1, col, bev=.04, samples=8, glow=0):
    """Closed Catmull-Rom outline in the side view (v forward, z up), extruded across from u0 to u1."""
    import bmesh
    n = len(pts); out = []
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        for k in range(samples):
            t = k / samples; t2, t3 = t * t, t * t * t
            out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    me = bpy.data.meshes.new('side'); bm = bmesh.new()
    a = [bm.verts.new((u0, -v, z)) for v, z in out]; b = [bm.verts.new((u1, -v, z)) for v, z in out]
    bm.faces.new(a); bm.faces.new(b[::-1]); m = len(out)
    for i in range(m):
        bm.faces.new((a[i], b[i], b[(i + 1) % m], a[(i + 1) % m]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('side', me); bpy.context.collection.objects.link(o)
    for f in o.data.polygons:
        f.use_smooth = len(f.vertices) == 4
    if bev:
        md = o.modifiers.new('bev', 'BEVEL'); md.width = bev; md.segments = 3; md.limit_method = 'ANGLE'; md.angle_limit = math.radians(35); md.harden_normals = True
        with bpy.context.temp_override(object=o, active_object=o):
            bpy.ops.object.modifier_apply(modifier=md.name)
    o.data.materials.append(mat(col, glow)); PARTS.append(o); return o

# ---------------- blue late-90s Timor S515 sedan (Sephia shape), 4.36 m, wheels at v ±1.25, u ±.76 ----------------
TBLUE, TBLUE_D = '#1f4fb0', '#143680'
side([(-2.17, .3), (-2.2, .66), (-2.12, .9), (-1.3, .97), (1.0, .98), (2.04, .9), (2.2, .68), (2.17, .3)], -.83, .83, TBLUE, .06)   # body to the belt line
side([(-1.3, .93), (-.98, 1.34), (.28, 1.38), (1.02, .93)], -.79, .79, GLASS, .03)                                                   # glasshouse, raked screens
side([(-1.0, 1.3), (-.9, 1.4), (.26, 1.42), (.42, 1.3)], -.8, .8, TBLUE, .03)                                                       # roof skin over the glass top
for v in (-1.25, 1.26):                                                                                                               # dark wheel wells
    for u in (-.84, .84):
        arch(u, v, .32, .4, .045, '#1a1a1a')
box(-.86, .86, -2.2, 2.2, .26, .42, '#2a2a2a', .05)                                                                                  # bumper line / sills
box(-.85, .85, 2.06, 2.2, .3, .54, TBLUE, .08)                                                                                        # body-colour front bumper
box(-.42, .42, 2.16, 2.21, .6, .76, '#1a1a1a', .02)                                                                                   # slim grille
box(-.09, .09, 2.2, 2.23, .62, .74, CHROME, .01)                                                                                      # badge
for u in (-.62, .62):
    box(u - .22, u + .2, 2.08, 2.17, .62, .78, '#fff7d0', .03, glow=1.4)                                                             # wrap headlights
    box(u - .24, u + .22, -2.2, -2.14, .64, .84, '#ff2a2a', .02, glow=.8)                                                             # wide tail lamps
    box(u - .2, u + .2, 2.17, 2.2, .38, .44, '#ffb020', .01, glow=.6)                                                                 # fog/indicators
box(-.3, .3, -2.21, -2.17, .5, .62, '#f4f0e2', .01)                                                                                    # plate
for v in (-.2, .9):
    for u in (-.835, .835):
        box(u - .004, u + .004, v - .006, v + .006, .42, .95, '#0e2050', 0)                                                           # door cuts
for v in (-.6, .45):
    for u in (-.84, .84):
        box(u - .012, u + .012, v - .09, v + .09, .84, .88, CHROME, 0)                                                                # handles
for u in (-.87, .87):
    box(u - .06, u + .06, .82, .96, 1.0, 1.1, TBLUE_D, .02)                                                                           # mirrors
box(-.5, .5, -2.12, -1.98, .96, 1.02, TBLUE_D, .02)                                                                                   # little boot spoiler lip
finish('timor')

# ---------------- early-90s Toyota Kijang (boxy MPV), 4.3 m, wheels at v 1.38 / -1.05, u ±.76 ----------------
KCREAM, KSTRIPE, KGREY = '#8f9499', '#8a3a1c', '#45464a'
box(-.84, .84, -2.08, 2.12, .4, 1.06, KCREAM, .07)                                                                                    # flat-sided body
side([(1.5, 1.04), (2.1, .98), (2.12, 1.08), (1.55, 1.14)], -.82, .82, KCREAM, .02)                                                   # short sloping bonnet
box(-.8, .8, -2.04, 1.5, 1.04, 1.68, GLASS, .04)                                                                                       # tall upright glass
box(-.83, .83, -2.08, 1.48, 1.66, 1.82, KCREAM, .05)                                                                                    # flat roof
for v0, v1 in ((1.36, 1.5), (.25, .35), (-.85, -.75), (-2.06, -1.9)):                                                                  # square pillars
    for u in (-.815, .815):
        box(u - .02, u + .02, v0, v1, 1.04, 1.68, KCREAM, .01)
for z0, z1 in ((.78, .84), (.88, .9)):                                                                                                  # two-tone side stripes
    for u in (-.845, .845):
        box(u - .006, u + .006, -2.06, 2.1, z0, z1, KSTRIPE, 0)
box(-.86, .86, -2.1, 2.14, .32, .5, KGREY, .03)                                                                                          # lower trim
box(-.9, .9, 2.12, 2.3, .34, .54, CHROME, .05)                                                                                            # chrome front bumper
box(-.9, .9, -2.26, -2.08, .34, .54, CHROME, .05)                                                                                        # chrome rear bumper
box(-.56, .56, 2.11, 2.15, .62, .96, '#1c1c1c', .02)                                                                                     # grille
for z in (.68, .76, .84, .92):
    box(-.54, .54, 2.14, 2.16, z, z + .02, CHROME, 0)
box(-.14, .14, 2.15, 2.17, .74, .86, '#d32b2b', .01)                                                                                     # badge
for u in (-.68, .68):
    box(u - .12, u + .12, 2.1, 2.16, .66, .92, '#fff7d0', .02, glow=1.4)                                                                  # square headlamps
    box(u - .08, u + .08, -2.1, -2.06, .62, .98, '#ff2a2a', .02, glow=.8)                                                                 # tall tail lamps
box(-.34, .34, -2.11, -2.07, .66, .8, '#f4f0e2', .01)                                                                                     # plate
for v in (-.8, .3, 1.42):
    for u in (-.845, .845):
        box(u - .004, u + .004, v - .006, v + .006, .5, 1.04, '#6e6650', 0)                                                             # door cuts
for u in (-.9, .9):
    box(u - .06, u + .06, 1.36, 1.5, 1.08, 1.24, '#1c1c1c', .02)                                                                          # mirrors
for u in (-.66, .66):
    box(u - .03, u + .03, -1.9, 1.2, 1.82, 1.88, '#2a2a2a', .01)                                                                          # roof rack rails
for v in (-1.4, -.4, .6):
    box(-.66, .66, v - .03, v + .03, 1.84, 1.9, '#2a2a2a', .01)
for v in (-1.05, 1.38):                                                                                                                   # wheel arches
    for u in (-.85, .85):
        arch(u, v, .4, .46, .05, KGREY)
finish('kijang')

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
RES = .75   # hundreds of copies of these go on screen: keep them low-poly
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
RES = 1.8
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

# ---------------- Roembstock: festival stage with the band's gear and all seven on it (the big sign is drawn in the app) ----------------
BLK, TRUSS = '#1a1a1c', '#9aa0a6'
box(-7.5, 7.5, -4.5, 4.5, -3.0, 1.2, '#2a2a2e', .04)                       # deck block, deep enough to sit into a slope
box(-7.6, 7.6, 4.42, 4.6, -3.0, 1.2, '#c8141e', .02)                       # red front skirt
box(-7.5, 7.5, -4.5, 4.5, 1.2, 1.32, '#8a5a30', .02)                       # plank floor
for u in (-7.2, 7.2):
    for v in (-4.2, 4.2):
        box(u - .18, u + .18, v - .18, v + .18, 1.3, 8.2, TRUSS, .02)       # truss towers
    box(u - .2, u + .2, -4.2, 4.2, 8.0, 8.5, TRUSS, .03)
for v in (-4.2, 4.2):
    box(-7.5, 7.5, v - .2, v + .2, 8.0, 8.5, TRUSS, .03)
box(-7.9, 7.9, -4.9, 4.9, 8.5, 8.75, '#1d1d1d', .03)                       # roof
box(-7.0, 7.0, -4.32, -4.22, 1.3, 8.0, '#20264a', .01)                     # backdrop
LAMPS = ['#ff3b30', '#ffd60a', '#34c759', '#0a84ff', '#ff9f0a', '#bf5af2', '#ff375f']
for i in range(7):
    sph(-6 + i * 2, 4.2, 7.8, .24, LAMPS[i], glow=2.2, seg=10)             # stage lights on the front truss
for u in (-6.3, 6.3):                                                       # PA stacks
    for k in range(3):
        z = 1.32 + k * 1.25
        box(u - .7, u + .7, 2.7, 3.8, z, z + 1.2, BLK, .04)
        cyl(u, 3.8, 0, .06, .42, '#4a4a50', axis='Y', seg=12, h=z + .6)
box(-1.7, 1.7, -3.7, -1.3, 1.32, 1.7, BLK, .03)                            # drum riser
cyl(0, -1.9, 0, .5, .55, '#c8141e', axis='Y', seg=14, h=2.28)              # kick
cyl(0, -1.62, 0, .03, .5, '#f4f0e2', axis='Y', seg=14, h=2.28)
cyl(-.45, -2.2, 2.85, 3.1, .24, '#c8141e', seg=12); cyl(.45, -2.2, 2.85, 3.1, .26, '#c8141e', seg=12)
cyl(-.95, -2.3, 2.4, 2.56, .28, '#dddddd', seg=12); cyl(1.05, -2.5, 1.95, 2.5, .34, '#c8141e', seg=12)
for u, z, r in ((-1.35, 3.25, .4), (1.4, 3.4, .46), (-1.5, 2.75, .3)):
    rod((u, -2.9, 1.7), (u, -2.9, z), .025, '#bbbbbb', seg=6)
    cyl(u, -2.9, z, z + .025, r, '#d9b45a', seg=14, bev=0)
for u in (-4.6, -3.2, 3.2):                                                 # amps
    box(u - .6, u + .6, -3.6, -2.9, 1.32, 2.6, BLK, .04)
    box(u - .5, u + .5, -2.92, -2.88, 1.45, 2.2, '#6a5a44', .01)
for u in (-2.6, 0, 2.6):                                                    # wedges and mic stands
    box(u - .5, u + .5, 3.3, 4.0, 1.32, 1.72, BLK, .06)
    rod((u, 2.7, 1.32), (u, 2.7, 2.85), .025, '#bbbbbb', seg=6)
    sph(u, 2.7, 2.9, .07, '#333333', seg=8)
box(4.6, 6.0, -.7, -.2, 2.25, 2.36, '#f4f0e2', .02)                         # keyboard
for u in (4.75, 5.85):
    rod((u, -.45, 1.32), (u, -.45, 2.25), .03, '#444444', seg=6)

def member(u, v, z, shirt, axe=None, arm=False):
    rod((u, v, z), (u, v, z + .9), .13, '#2a2a2e', seg=8)
    rod((u, v, z + .9), (u, v, z + 1.45), .22, shirt, seg=10)
    sph(u, v, z + 1.68, .17, '#b07a4a', seg=10)
    if axe:                                                                 # guitar or bass slung across
        box(u - .3, u + .12, v + .2, v + .28, z + .95, z + 1.3, axe, .05)
        rod((u + .1, v + .24, z + 1.15), (u + .75, v + .24, z + 1.5), .03, '#3a2a1a', seg=6)
    if arm:
        rod((u + .2, v, z + 1.4), (u + .38, v, z + 2.0), .05, '#b07a4a', seg=6)
member(0, 2.3, 1.32, '#c8302a', arm=True)                                   # vocals
member(-2.6, 2.1, 1.32, '#2f5fa8', axe='#e2c44c')                           # guitar
member(2.6, 2.1, 1.32, '#f4f0e2', axe='#c8141e')                            # bass
member(-4.9, .6, 1.32, '#2f8f45', axe='#16161a')                            # second guitar
member(0, -3.1, 1.5, '#e08a2e', arm=True)                                   # drums
member(5.3, -1.0, 1.32, '#8a4fb3')                                          # keys
member(3.9, 1.0, 1.32, '#e2c44c', arm=True)                                 # backing vocals
finish('stage')

bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_apply=True, export_yup=True,
                          export_materials='EXPORT', export_normals=True, export_texcoords=False)
print('EXPORTED', OUT)
