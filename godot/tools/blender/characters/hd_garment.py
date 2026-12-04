"""S55: the coach's clothes made from its full Meshy original (~676k
triangles), for the menus' picture, with the blender-clothing skill's
garment.py (vendored in ../clothing).

    blender -b -P tools/blender/characters/hd_garment.py -- <hd.glb> <built.glb> <mask.png> <out.glb>
        <garment> [<garment> ...] [the coach's figures.json opts]

The original is posed in the menu stance as coach_hd_pose.py does (the
built figure's skeleton, weights and skin/hair mask). In that same pass each
garment (a garments.json name) is made from it: the region cut by its recipe
(hems and colour edges as planes, each vertex by the bone that leads it), the
original's faces there welded, reduced to DEC faces and relaxed over the
bumps at EASE off the skin, painted with the recipe before it moves, the
colour edges cut sharp (sharpen), made THICK, the recipe's extras (horns,
studs), the original's weights (no arm weights on legwear), and the skin it
covers hidden. Out: <out.glb> (the posed original without what all of them
hide), and next to it <garment>.glb (posed, static), <garment>_body.glb
(the original without what that garment alone hides) and <garment>_5k.glb
(S55c: the fight's garment, rest pose, skinned, in budget: export_combat).

Knobs (environment): EASE, SMOOTH, DEC, THICK, HEM_HD, INSET, PEN=1 (the
poke-through count, minutes), OVERRIDE='{json}' (a trial change to the
recipe), ARMPIT, BARE_RANGE, DEBUG. The method and what each fix was for: sprints/S55.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "clothing"))   # garment.py of the blender-clothing skill (MIT), vendored
argv = sys.argv[sys.argv.index("--") + 1:]
pos = [a for a in argv if not a.startswith("--")]
HD, BUILT, MASK, OUT = pos[:4]
GARMENTS = pos[4:]   # the garments (garments.json names) to make from the original
# meshy_fighter reads its own argv: the original in, our out
sys.argv = [sys.argv[0], "--", HD, OUT, f"--hd_src={HD}"] + [a for a in argv if a.startswith("--")]
import meshy_fighter as mf  # noqa: E402
import rig_anims  # noqa: E402

FRAME = int(mf.OPT.get("frame", "0"))
import time  # noqa: E402
T0 = time.time()


def lap(what):
    print(f"[tick] time {what} {round(time.time() - T0)} s", flush=True)


def transfer_weights(lo, hi):
    for g in lo.vertex_groups:
        hi.vertex_groups.new(name=g.name)
    dt = hi.modifiers.new("weights", "DATA_TRANSFER")
    dt.object = lo
    dt.use_vert_data = True
    dt.data_types_verts = {"VGROUP_WEIGHTS"}
    dt.vert_mapping = "POLYINTERP_NEAREST"
    dt.layers_vgroup_select_src = "ALL"
    dt.layers_vgroup_select_dst = "NAME"
    bpy.context.view_layer.objects.active = hi
    bpy.ops.object.modifier_apply(modifier=dt.name)
    mf.LOG["hd_weighted"] = sum(1 for v in hi.data.vertices if v.groups)
    mf.LOG["hd_verts"] = len(hi.data.vertices)


def mask_from_built(hi):
    """Each vertex of the original: the mask texel under its nearest point
    on the built figure (both in the rest pose)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=BUILT)
    new = [o for o in bpy.data.objects if o not in before]
    built = next(o for o in new if o.type == "MESH")
    for md in list(built.modifiers):
        built.modifiers.remove(md)
    me = built.data
    mw = built.matrix_world
    verts = [mw @ v.co for v in me.vertices]
    me.calc_loop_triangles()
    lts = list(me.loop_triangles)
    bvh = BVHTree.FromPolygons(verts, [tuple(t.vertices) for t in lts])
    BODY["built"] = bvh   # the fight's 5k body as the game has it (export_combat)
    # its skin weights too: the fight's garment moves with this body, not
    # with the original (built_weights)
    names = {g.index: g.name for g in built.vertex_groups}
    vw = [{names[x.group]: x.weight for x in v.groups} for v in me.vertices]
    arm = ("upper_arm", "forearm", "hand", "thumb", "finger")
    def armish(w):
        return bool(w) and max(w, key=w.get).split(".")[0] in arm
    keep = [i for i, t in enumerate(lts) if not all(armish(vw[k]) for k in t.vertices)]
    BODY["built_w"] = (verts, [tuple(t.vertices) for t in lts], vw,
                       BVHTree.FromPolygons(verts, [tuple(lts[i].vertices) for i in keep]), keep)
    uv = me.uv_layers.active.data
    img = bpy.data.images.load(MASK)
    W, H = img.size
    px = list(img.pixels)
    ch = img.channels

    def sample(u, v):
        x = min(W - 1, max(0, int(u * W)))
        y = min(H - 1, max(0, int(v * H)))  # Blender's pixels start at the bottom, as UVs do
        i = (y * W + x) * ch
        return px[i], px[i + 1]

    attr = hi.data.color_attributes.new("mask", "FLOAT_COLOR", "POINT")
    far = 0
    for v in hi.data.vertices:
        p, _, fi, d = bvh.find_nearest(v.co)
        if fi is None:
            attr.data[v.index].color = (0, 0, 0, 1)
            continue
        if d > 0.01:
            far += 1
        t = lts[fi]
        a, b, c = (verts[i] for i in t.vertices)
        # barycentric weights of p in a b c
        v0, v1, v2 = b - a, c - a, p - a
        d00, d01, d11 = v0.dot(v0), v0.dot(v1), v1.dot(v1)
        d20, d21 = v2.dot(v0), v2.dot(v1)
        den = d00 * d11 - d01 * d01 or 1e-12
        wb = (d11 * d20 - d01 * d21) / den
        wc = (d00 * d21 - d01 * d20) / den
        wa = 1.0 - wb - wc
        ua, ub, uc = (uv[li].uv for li in t.loops)
        u = wa * ua.x + wb * ub.x + wc * uc.x
        w = wa * ua.y + wb * ub.y + wc * uc.y
        r, g = sample(u, w)
        attr.data[v.index].color = (r, g, 0.0, 1.0)
    hi.data.color_attributes.active_color = attr
    mf.LOG["mask_far_verts"] = far
    for o in new:
        bpy.data.objects.remove(o)


def recipe_lib():
    """coach_garment.py's recipe code (Body, dominant, paint, where…),
    without its main(): the same cut and colours as the 5k garments."""
    path = os.path.join(HERE, "coach_garment.py")
    code = open(path).read().rsplit("\nmain()", 1)[0]
    ns = {"__name__": "coach_garment_lib", "__file__": path}
    keep = sys.argv
    sys.argv = ["x", "--", "a", "b", "/tmp/x/y/z"]
    exec(compile(code, path, "exec"), ns)
    sys.argv = keep
    return ns


RECIPES = os.path.join(HERE, "..", "..", "..", "art", "equipment", "garments.json")


def region_of(L, K, r, hi):
    """The vertices of the original inside the garment, by its recipe (the
    hems as heights, the sleeve as a plane down the arm, each vertex by the
    bone it follows most), and its tpar (0 top hem, 1 bottom)."""
    import json
    from mathutils import Vector
    r = {**L["DEFAULTS"][r["kind"]], **r}
    B = K.bones
    names = {g.index: g.name for g in hi.vertex_groups}

    def dom(v):
        if not v.groups:
            return ""
        return names[max(v.groups, key=lambda g: g.weight).group]
    kind = r["kind"]
    if kind == "torso":
        top = K.neck - r["top"]
        bottom = K.waist - r["bottom"]
        sleeve = {}
        for s in ".L", ".R":
            t = r["sleeve"]
            a, b = B["upper_arm" + s] if t <= 1 else B["forearm" + s]
            f = t if t <= 1 else t - 1
            sleeve[s] = (a.lerp(b, f), (b - a).normalized())

        def keep(co, d):
            if co.z > top:
                return False
            if d.split(".")[0] in ("head", "neck"):
                return False
            if d.split(".")[0] in ("upper_arm", "forearm", "hand") or d.startswith("shoulder"):
                at, n = sleeve[".L" if co.x > 0 else ".R"]
                return (co - at).dot(n) <= 0
            if co.z < bottom:
                return False
            return d in ("hips", "spine", "chest", "root") or d.startswith("thigh")
        span = (top, bottom)
    elif kind == "pants":
        top = K.waist - (K.waist - K.ankle) * r["start"] - r["top"]
        hem = K.waist - (K.waist - K.ankle) * r["hem"]

        def keep(co, d):
            return hem <= co.z <= top and d.split(".")[0] in ("hips", "spine", "thigh", "shin", "foot", "root")
        span = (top, hem)
    else:   # boots
        top = K.ankle + (K.knee - K.ankle) * r["top"]

        def keep(co, d):
            return co.z <= top and d.split(".")[0] in ("shin", "foot")
        span = (top, -0.01)
    region = [v.index for v in hi.data.vertices if keep(v.co, dom(v))]
    return region, (lambda co: (span[0] - co.z) / (span[0] - span[1])), r


DOM = []    # the original's vertex -> the bone that leads it (shell, once)
BODY = {}   # the original's BVH in the rest pose (shell, once)
RIM = {}    # garment -> its open edge's vertices (before it is made thick)
ONE = {}    # garment -> its vertex count before it is made thick (the inside follows: export_combat)
HIDE = {}   # garment -> the original's vertices it hides (kept off the original: each garment hides its own)
CAND = {}   # garment -> the original's vertices round it (sets: groups on the original would lead its bones)
OWN = ("Cand_", "Hidden_", "G_")   # this script's groups on the original, not bones


def bone_dom(f, deform, bnames):
    """The bone that leads a face's most weighted vertex (our own groups left out)."""
    best, w = "", 0.0
    for v in f.verts:
        for gi, gw in v[deform].items():
            if gw > w and not bnames[gi].startswith(OWN):
                best, w = bnames[gi], gw
    return best


def select_only(objs, active=None):
    """_bpyx.select_only, past the None the view layer lists after the
    importer's objects are removed."""
    for o in bpy.context.view_layer.objects:
        if o is not None:
            o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active or (objs[0] if objs else None)


def islands_drop(bm, frac=0.02):
    seen, islands = set(), []
    for f in bm.faces:
        if f in seen:
            continue
        isl, todo = [], [f]
        seen.add(f)
        while todo:
            g = todo.pop()
            isl.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen:
                        seen.add(h)
                        todo.append(h)
        islands.append(isl)
    total = len(bm.faces)
    crumbs = [f for isl in islands if len(isl) < total * frac for f in isl]
    bmesh.ops.delete(bm, geom=crumbs, context="FACES_ONLY")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    return len(crumbs)


def shell(L, K, hi, r, keep, planes, edges_t, span, tpar, name, ease, smooth, paint_at):
    """The garment's mesh: the original's faces round the region (1 cm
    more, so the planes have cloth to cut), welded (Meshy splits the skin at
    every UV seam), brought down to DEC faces and relaxed `smooth` passes,
    held `ease` off the original's skin: a cloth stretched over the body's
    and the original top's bumps, not into them. Then cut clean by the
    hems' planes and the colour edges, the faces outside the recipe and the
    crumbs dropped, painted, and the hem's ragged outline relaxed."""
    import numpy as np
    from mathutils.bvhtree import BVHTree
    me = hi.data
    names = {g.index: g.name for g in hi.vertex_groups}
    def dom_v(v):
        gs = [g for g in v.groups if not names[g.group].startswith(OWN)]
        if not gs:
            return ""
        return names[max(gs, key=lambda g: g.weight).group]
    # the skin hidden under it: 1.5 cm in from the hems, or the gap between
    # the cloth (eased out) and the skin shows dark under the hem
    if not DOM:   # the bone leading each vertex of the original, once for all garments
        DOM.extend(dom_v(v) for v in me.vertices)
    grown = {v.index for v in me.vertices if keep(v.co, DOM[v.index], True)}
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v.index in grown for v in f.verts)], context="FACES")
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    tmp = bpy.data.meshes.new(name + "_tmp")
    bm.to_mesh(tmp)
    bm.free()
    t = bpy.data.objects.new(name + "_tmp", tmp)
    bpy.context.scene.collection.objects.link(t)
    for vg in hi.vertex_groups:
        t.vertex_groups.new(name=vg.name)
    dec_to = int(os.environ.get("DEC", "8000"))
    if len(tmp.polygons) > dec_to:
        dm = t.modifiers.new("dec", "DECIMATE")
        dm.ratio = dec_to / len(tmp.polygons)
        with bpy.context.temp_override(object=t, active_object=t):
            bpy.ops.object.modifier_apply(modifier="dec")
    bm = bmesh.new()
    bm.from_mesh(t.data)
    bpy.data.objects.remove(t)
    # relax, kept off the skin
    if "rest" not in BODY:
        me.calc_loop_triangles()
        BODY["rest"] = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(lt.vertices) for lt in me.loop_triangles])
    body = BODY["rest"]
    bm.verts.index_update()
    bm.verts.ensure_lookup_table()
    nv = len(bm.verts)
    X = np.array([v.co[:] for v in bm.verts])
    E = np.array([(e.verts[0].index, e.verts[1].index) for e in bm.edges])
    deg = np.bincount(E.ravel(), minlength=nv).astype(float)[:, None]
    def clear(X):
        n = 0
        for i in range(nv):
            p = Vector(X[i])
            loc, nrm, _, dist = body.find_nearest(p)
            if loc is None:
                continue
            e = ease(p)
            h = (p - loc).dot(nrm)
            if h < e:
                X[i] = loc + nrm * e
                n += 1
        return n
    pushed = clear(X)
    home = X.copy()
    # a spring to where it began, strong near the open edge (a free hem
    # shrank into the body), weak inside (or the bumps come back)
    ring = np.full(nv, 99)
    front = [v.index for v in bm.verts if v.is_boundary]
    ring[front] = 0
    for k in range(1, 4):
        nxt = set()
        for i in front:
            for e in bm.verts[i].link_edges:
                j = e.other_vert(bm.verts[i]).index
                if ring[j] > k:
                    ring[j] = k
                    nxt.add(j)
        front = list(nxt)
    anchor = np.where(ring <= 3, float(os.environ.get("ANCHOR", "0.08")), float(os.environ.get("ANCHOR_IN", "0.005")))[:, None]
    for k in range(smooth):
        S = np.zeros_like(X)
        np.add.at(S, E[:, 0], X[E[:, 1]])
        np.add.at(S, E[:, 1], X[E[:, 0]])
        X = (X * 0.5 + 0.5 * S / np.maximum(deg, 1)) * (1 - anchor) + home * anchor
        if k % 5 == 4 or k == smooth - 1:
            pushed = clear(X)
    for v in bm.verts:
        v.co = X[v.index]
    print("[tick] relax", name, {"faces": len(bm.faces), "passes": smooth, "held_off_skin": pushed}, flush=True)
    deform = bm.verts.layers.deform.verify()
    bnames = [g.name for g in hi.vertex_groups]
    for co, no in planes:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=co, plane_no=no)
    for tt in edges_t:
        if 0 < tt < 1:
            z = span[0] + (span[1] - span[0]) * tt
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5,
                                   plane_co=Vector((0, 0, z)), plane_no=Vector((0, 0, 1)))
    gone = []
    for f in bm.faces:
        c = f.calc_center_median()
        d = bone_dom(f, deform, bnames)
        if not keep(c, d, False):
            gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context="FACES_ONLY")
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    crumbs = islands_drop(bm)
    # one shell seen from outside: the original's top lies over its skin,
    # and squeezed together some faces came out turned in (unseen)
    B = K.bones
    def out_of(f):
        d = bone_dom(f, deform, bnames)
        c = f.calc_center_median()
        if d.split(".")[0] in ("hips", "spine", "chest", "root", "neck", "") or d not in B:
            a, b = B["hips"][0].copy(), B["chest"][1].copy()
            a.x = b.x = a.y = b.y = 0.0
        else:
            a, b = B[d]
        return c - L["closest_on"](c, a, b)
    bm.normal_update()
    flipped = 0
    for f in bm.faces:
        if f.normal.dot(out_of(f)) < 0:
            f.normal_flip()
            flipped += 1
    edge_cuts = sharpen(bm, paint_at, deform, bnames)
    colours = [paint_at(f.calc_center_median(), bone_dom(f, deform, bnames)) for f in bm.faces]
    opened = [f for f, h in zip(bm.faces, colours) if h is None]
    if opened:
        bmesh.ops.delete(bm, geom=opened, context="FACES_ONLY")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        islands_drop(bm)
        bm.faces.ensure_lookup_table()
        colours = [paint_at(f.calc_center_median(), bone_dom(f, deform, bnames)) for f in bm.faces]
    # the hem's outline where no plane cut it (the bones' borders) is
    # ragged: relax it along itself
    rim = [v for v in bm.verts if v.is_boundary]
    for _ in range(int(os.environ.get("RIM", "10"))):
        nxt = {}
        for v in rim:
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2:
                nxt[v] = v.co * 0.5 + (nb[0].co + nb[1].co) * 0.25
        for v, co in nxt.items():
            v.co = co
    bm.normal_update()
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    mats = {}
    for f, h in zip(out.polygons, colours):
        if h not in mats:
            m = bpy.data.materials.new("cloth_" + h.lstrip("#"))
            m.use_nodes = True
            bsdf = next(nd for nd in m.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
            bsdf.inputs["Base Color"].default_value = L["hexcol"](h)
            bsdf.inputs["Roughness"].default_value = 0.9
            out.materials.append(m)
            mats[h] = len(out.materials) - 1
        f.material_index = mats[h]
    g = bpy.data.objects.new(name, out)
    bpy.context.scene.collection.objects.link(g)
    # the skin hidden: what the cloth really covers (a ray out along the
    # skin's normal meets it), INSET in from its edge (the cloth stands off
    # the skin by the ease: right at the hem the gap would show)
    from mathutils.kdtree import KDTree
    out.calc_loop_triangles()
    cloth = BVHTree.FromPolygons([v.co for v in out.vertices], [tuple(lt.vertices) for lt in out.loop_triangles])
    rim_pts = [out.vertices[i].co for e in out.edges if False for i in e.vertices]
    bme = bmesh.new()
    bme.from_mesh(out)
    rim_pts = [v.co.copy() for v in bme.verts if v.is_boundary]
    bme.free()
    kd = KDTree(len(rim_pts))
    for i, p in enumerate(rim_pts):
        kd.insert(p, i)
    kd.balance()
    inset = float(os.environ.get("INSET", "0.015"))
    region = set()
    ax = armhole_x(K, r)
    for i in grown:
        v = me.vertices[i]
        # a sleeveless top: the arm's own skin stays (its inside faces the
        # cloth and the ray met it: holes in the arm)
        if ax is not None and DOM[i].split(".")[0] in ("upper_arm", "forearm", "hand") and not chest_side(v.co, ax):
            continue
        # under the cloth, or poking out through it (the male's shoulder pads
        # are the original's own skin at the armpit)
        if cloth.ray_cast(v.co + v.normal * 0.0005, v.normal, 0.05)[0] is None and \
                cloth.ray_cast(v.co - v.normal * 0.0005, -v.normal, 0.03)[0] is None:
            continue
        if kd.find(v.co)[2] < inset:
            continue
        region.add(i)
    CAND[name] = grown   # for the posed check (posed_hide)
    print("[tick] shell", name, {"colour_cuts": edge_cuts, "region": len(region), "faces": len(out.polygons), "crumbs": crumbs, "flipped": flipped}, flush=True)
    return g, region


def sharpen(bm, paint_at, deform, bnames, steps=8):
    """Colour edges that are not bands (patches, the front and the sides, an
    open front) along the recipe's own line: every edge whose two ends get
    another colour is split where the colour changes (bisection along it),
    and the two new points of a face joined, so no face straddles the line
    (painted per face over it, it came out in saw teeth)."""
    def bone_v(v):
        best, w = "", 0.0
        for gi, gw in v[deform].items():
            if gw > w and not bnames[gi].startswith(OWN):
                best, w = bnames[gi], gw
        return best
    col = {v: paint_at(v.co, bone_v(v)) for v in bm.verts}
    cuts = []
    for e in bm.edges:
        a, b = e.verts
        if col[a] == col[b]:
            continue
        d = bone_v(a)
        lo, hi = 0.0, 1.0
        for _ in range(steps):
            m = (lo + hi) / 2
            if paint_at(a.co.lerp(b.co, m), d) == col[a]:
                lo = m
            else:
                hi = m
        cuts.append((e, a, (lo + hi) / 2))
    new = set()
    for e, a, t in cuts:
        if not e.is_valid:
            continue
        _, v = bmesh.utils.edge_split(e, a, t)
        new.add(v)
    joined = 0
    for f in list(bm.faces):
        if not f.is_valid:
            continue
        vs = [v for v in f.verts if v in new]
        for i in range(0, len(vs) - 1, 2):
            try:
                bmesh.ops.connect_verts(bm, verts=[vs[i], vs[i + 1]])
                joined += 1
            except (ValueError, RuntimeError):
                pass
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.faces.ensure_lookup_table()
    return joined


ARM = ("upper_arm", "forearm", "hand", "shoulder", "thumb", "finger")


TRUNK_R = {}   # (z cm, 22.5° bin) -> the trunk's own skin's furthest reach there (trunk_reach)


def trunk_reach(hi):
    """How far the trunk's own skin (hips, spine, chest-led) reaches from
    the body's axis, per centimetre of height and per 22.5° round it."""
    names = {g.index: g.name for g in hi.vertex_groups}
    for v in hi.data.vertices:
        if not v.groups:
            continue
        if names[max(v.groups, key=lambda g: g.weight).group] not in ("hips", "spine", "chest"):
            continue
        k = (round(v.co.z * 100), int((math.degrees(math.atan2(v.co.y, v.co.x)) + 180) // 22.5) % 16)
        TRUNK_R[k] = max(TRUNK_R.get(k, 0.0), math.hypot(v.co.x, v.co.y))


def chest_side(co, ax, m=0.0):
    """Skin inside a sleeveless armhole that lies within the trunk's own
    reach there (the male's pads, weighted to his arm), not the arm's own
    skin beside the chest (the female's arm hangs against it)."""
    if abs(co.x) > ax + m:
        return False
    z = round(co.z * 100)
    b = int((math.degrees(math.atan2(co.y, co.x)) + 180) // 22.5) % 16
    r = max(TRUNK_R.get((z + dz, (b + db) % 16), 0.0) for dz in (-1, 0, 1) for db in (-1, 0, 1))
    return math.hypot(co.x, co.y) <= r + 0.005


def armhole_x(K, r):
    """A sleeveless top's armhole: |x| of its vertical cut (recipe_of), else None."""
    if r["kind"] != "torso" or r["sleeve"] > 0:
        return None
    B = K.bones
    return min(abs(B["upper_arm.L"][0].x), abs(B["upper_arm.R"][0].x)) + r["sleeve"] * 0.02


def own_bones(g, kind, waist_top=9.0, sleeveless=None):
    """The weights the garment keeps. The original weights some waist skin
    to the arm that hung against it (in the menu pose it went off with the
    hand: a spike at the hem): an arm-led vertex no further from the trunk's
    axis than the trunk's own skin at its height is trunk skin, and takes
    the weights of the nearest trunk-led one. Boots keep the leg's only."""
    from mathutils.kdtree import KDTree
    groups = {vg.index: vg.name for vg in g.vertex_groups}
    me = g.data
    def lead(v):
        return groups[max(v.groups, key=lambda x: x.weight).group].split(".")[0] if v.groups else ""
    leads = [lead(v) for v in me.vertices]
    trunk = [v for v, l in zip(me.vertices, leads) if l in ("hips", "spine", "chest", "root")]
    fixed = 0
    if trunk:
        rad = {}
        for v in trunk:
            k = round(v.co.z, 2)
            rad[k] = max(rad.get(k, 0.0), math.hypot(v.co.x, v.co.y))
        kd = KDTree(len(trunk))
        for i, v in enumerate(trunk):
            kd.insert(v.co, i)
        kd.balance()
        for v, l in zip(me.vertices, leads):
            if sleeveless is not None and chest_side(v.co, sleeveless):
                # a top without sleeves does not go with the arm: only the
                # trunk's and the shoulder's weights; none left, the nearest
                # trunk vertex's
                arm = [x for x in v.groups if groups[x.group].split(".")[0] in ARM and groups[x.group].split(".")[0] != "shoulder"]
                if not arm:
                    continue
                for x in arm:
                    g.vertex_groups[x.group].remove([v.index])
                fixed += 1
                if v.groups:
                    continue
                src = trunk[kd.find(v.co)[1]]
                for x in src.groups:
                    g.vertex_groups[x.group].add([v.index], x.weight, "REPLACE")
                continue
            if l not in ARM or l == "shoulder" or v.co.z > waist_top:
                continue
            r = max(rad.get(round(v.co.z, 2) + d, 0.0) for d in (-0.01, 0.0, 0.01))
            if math.hypot(v.co.x, v.co.y) > r + 0.005:
                continue
            src = trunk[kd.find(v.co)[1]]
            for x in list(v.groups):
                g.vertex_groups[x.group].remove([v.index])
            for x in src.groups:
                g.vertex_groups[x.group].add([v.index], x.weight, "REPLACE")
            fixed += 1
    if kind in ("pants", "skirt", "boots"):
        # the hands rest against the thighs in the rest pose: the nearest-face
        # weights gave the hips some of the arm (flaps to the hands)
        legs = [v for v, l in zip(me.vertices, leads) if l not in ARM]
        kdl = KDTree(max(len(legs), 1))
        for i, v in enumerate(legs):
            kdl.insert(v.co, i)
        kdl.balance()
        for v in me.vertices:
            arm = [x for x in v.groups if groups[x.group].split(".")[0] in ARM]
            if not arm:
                continue
            for x in arm:
                g.vertex_groups[x.group].remove([v.index])
            fixed += 1
            if not v.groups and legs:
                for x in legs[kdl.find(v.co)[1]].groups:
                    g.vertex_groups[x.group].add([v.index], x.weight, "REPLACE")
    if kind == "boots":
        for v in me.vertices:
            for x in list(v.groups):
                if groups[x.group].split(".")[0] not in ("shin", "foot", "toe"):
                    g.vertex_groups[x.group].remove([v.index])
    return fixed


def recipe_of(L, K, r):
    """keep(co, bone, loose), the planes, the colour edges and the span
    (top, bottom heights) of a garment, from its recipe: the same cut as
    coach_garment.py's from_body()."""
    r = {**L["DEFAULTS"][r["kind"]], **r}
    B = K.bones
    kind = r["kind"]
    up = Vector((0, 0, 1))
    planes = []
    if kind == "torso":
        top = K.neck - r["top"]
        # S55b: the original's waist sits higher than the 40k figure's belt line:
        # at K.waist the hem left a strip of belly over the belt (today's 5k top
        # reaches it). Down HEM_HD, behind the belt; a crop top (bottom < 0) as is
        bottom = K.waist - r["bottom"] - (r.get("hem_hd", float(os.environ.get("HEM_HD", "0.04"))) if r["bottom"] >= 0 else 0.0)
        planes += [(Vector((0, 0, top)), up), (Vector((0, 0, bottom)), up)]
        sleeve = {}
        for s in ".L", ".R":
            t = r["sleeve"]
            a, b = B["upper_arm" + s] if t <= 1 else B["forearm" + s]
            f = t if t <= 1 else t - 1
            sleeve[s] = (a.lerp(b, f), (b - a).normalized())
            planes.append(sleeve[s])

        # the cuff's colour edge, cut clean across the sleeve (painted per
        # face it came out in saw teeth)
        cf = r.get("cuff")
        if cf and r["sleeve"] - cf[0] > 0:
            t = r["sleeve"] - cf[0]
            for s in ".L", ".R":
                a, b = B["upper_arm" + s] if t <= 1 else B["forearm" + s]
                planes.append((a.lerp(b, t if t <= 1 else t - 1), (b - a).normalized()))

        # sleeveless (sleeve <= 0): the armhole a vertical cut the same on
        # both sides, in from the shoulder joint (the plane down the arm bit
        # into the male's chest where the original weights his pads to the arm)
        ax = None
        if r["sleeve"] <= 0:
            ax = min(abs(B["upper_arm.L"][0].x), abs(B["upper_arm.R"][0].x)) + r["sleeve"] * 0.02
            planes += [(Vector((ax, 0, 0)), Vector((1, 0, 0))), (Vector((-ax, 0, 0)), Vector((1, 0, 0)))]
            print("[tick] armhole x", round(ax, 3), flush=True)

        def keep(co, d, loose):
            m = {True: 0.01, False: 0.0}.get(loose, loose)
            if co.z > top + m:
                return False
            if d.split(".")[0] in ("head", "neck"):
                return False
            if ax is not None and (d.split(".")[0] in ("upper_arm", "forearm", "hand") or d.startswith("shoulder")):
                if d.split(".")[0] in ("hand", "forearm") or co.z < bottom - m:
                    return False
                at, n = sleeve[".L" if co.x > 0 else ".R"]
                return chest_side(co, ax, m) or (co - at).dot(n) <= m   # either cut keeps it
            if d.split(".")[0] in ("upper_arm", "forearm", "hand") or d.startswith("shoulder"):
                at, n = sleeve[".L" if co.x > 0 else ".R"]
                return (co - at).dot(n) <= m
            if co.z < bottom - m:
                return False
            return d in ("hips", "spine", "chest", "root") or d.startswith("thigh")
        span = (top, bottom)
    elif kind == "pants":
        top = K.waist - (K.waist - K.ankle) * r["start"] - r["top"]
        hem = K.waist - (K.waist - K.ankle) * r["hem"]
        planes += [(Vector((0, 0, top)), up), (Vector((0, 0, hem)), up)]

        def keep(co, d, loose):
            m = {True: 0.01, False: 0.0}.get(loose, loose)
            return hem - m <= co.z <= top + m and d.split(".")[0] in ("hips", "spine", "thigh", "shin", "foot", "root")
        span = (top, hem)
    else:   # boots
        top = K.ankle + (K.knee - K.ankle) * r["top"]
        planes.append((Vector((0, 0, top)), up))

        def keep(co, d, loose):
            return co.z <= top + {True: 0.01, False: 0.0}.get(loose, loose) and d.split(".")[0] in ("shin", "foot")
        span = (top, -0.01)
    edges = [t for t0, t1, _ in r.get("bands", []) for t in (t0, t1)]
    for st in r.get("stripes", []):
        x = st["from"]
        while x < st.get("to", 1.0) - 1e-6:
            edges.append(x)
            x += st["every"]
    edges += [t for p in r.get("puff", []) for t in p[:2]]
    return r, keep, planes, edges, span, (lambda co: (span[0] - co.z) / (span[0] - span[1]))


def ease_of(base, r, tpar):
    """The cloth's distance off the skin at a point: the HD base (EASE, not
    the 5k recipe's: the original is not the 40k figure) and what the recipe
    adds along the garment, as coach_garment.py's from_body(): a pair of
    trousers' bag and flare, a boot's cuff, the puffs."""
    kind = r["kind"]

    def ease(co):
        t = min(max(tpar(co), 0.0), 1.0)
        e = base
        if kind == "pants":
            e += r["bag"] * math.sin(math.pi * min(t / 0.85, 1.0)) + r["flare"] * t * t
        if kind == "boots":
            e += r["cuff"] * max(0.0, (0.25 - t) / 0.25)
        for t0, t1, extra in r.get("puff", []):
            if t0 < t < t1:
                e += extra * math.sin(math.pi * (t - t0) / (t1 - t0))
        return e
    return ease


def paint_of(L, K, r, tpar):
    """A face's colour by its centre and the bone that leads it, as
    coach_garment.py's colour(): paint(), the sleeve's own colour and cuff;
    None where an `open` front cuts it away."""
    def paint(c, d):
        t = tpar(c)
        if r["kind"] == "torso":
            _, ang = L["where"](K, "torso", c)
            if any(abs((ang + 270) % 360 - 180) <= o["width"] / 2 and o.get("from", 0) <= t <= o.get("to", 1)
                   for o in r.get("open", [])):
                return None
        h = L["paint"](K, r["kind"], r, t, c)
        if r["kind"] == "torso" and d.startswith(("upper_arm", "forearm")):
            h = r.get("sleeve_col", h)
            cuff = r.get("cuff")
            if cuff and L["along_arm"](K, c) >= r["sleeve"] - cuff[0]:
                h = cuff[1]
        return h
    return paint


def hd_garments(hi, rig):
    """S55: each garment made again from the full original with the
    blender-clothing skill (garment.py) as geoset + mesh: its mesh by the
    recipe (garments.json, the same cut as the 5k one: shell() above), the
    original's weights (garment.py's transfer), the original's faces under
    it hidden (garment.py's mask), the recipe's rigid extras (horns…) as
    coach_garment.py adds them; each face painted by the recipe (bands,
    patches…) at its own centre."""
    import json
    import garment as gm
    L = recipe_lib()
    L["MODELS_DIR"] = os.path.join(HERE, "..", "..", "..", "art", "equipment", "out", "models")
    K = L["Body"](hi, rig)
    trunk_reach(hi)
    recipes = json.load(open(RECIPES))
    out = []
    ease = float(os.environ.get("EASE", "0.006"))
    smooth = int(os.environ.get("SMOOTH", "60"))
    for name in GARMENTS:
        rec = {**recipes[name], **json.loads(os.environ.get("OVERRIDE", "{}"))}   # a trial change to the recipe
        r, keep, planes, edges, span, tpar = recipe_of(L, K, rec)
        g, region = shell(L, K, hi, r, keep, planes, edges, span, tpar, name, ease_of(ease, r, tpar), smooth,
                          paint_of(L, K, r, tpar))
        lap("shell " + name)
        # a cloth, not a sheet: one layer showed its inside dark where the
        # eye goes past the edge (the back collar over a lower front neckline,
        # the armhole); the inside, THICK in, with the same colours
        th = float(os.environ.get("THICK", "0.0025"))
        bme = bmesh.new()
        bme.from_mesh(g.data)
        RIM[name] = [v.index for v in bme.verts if v.is_boundary]   # solidify keeps these indices
        ONE[name] = len(bme.verts)
        bme.free()
        if th > 0:
            sm = g.modifiers.new("thick", "SOLIDIFY")
            sm.thickness, sm.offset, sm.use_rim = th, -1.0, True
            with bpy.context.temp_override(object=g, active_object=g):
                bpy.ops.object.modifier_apply(modifier="thick")
        bpy.context.view_layer.update()
        gm.bx.select_only = select_only
        gm._transfer_weights(g, hi, 4)
        bones = {b.name for b in rig.data.bones}
        for v in list(g.vertex_groups):
            if v.name not in bones:
                g.vertex_groups.remove(v)
        HIDE[name] = set(region)
        # (only below the armpits: at the armhole the arm's weights are right;
        # a sleeveless top, up to ARMPIT under them: the side there, within the trunk's reach, is
        # trunk cloth, and with the arm's weights the arm coming down dragged it
        # out in a flap, black in the picture between arm and chest)
        stray = own_bones(g, r["kind"], min(K.bones["upper_arm.L"][0].z, K.bones["upper_arm.R"][0].z) - (float(os.environ.get("ARMPIT", "0.02")) if armhole_x(K, r) is not None else 0.1),
                          sleeveless=armhole_x(K, r))
        if os.environ.get("DEBUG"):
            gn = {vg.index: vg.name for vg in g.vertex_groups}
            odd = [v for v in g.data.vertices if v.co.z < 0.9 and abs(v.co.x) > 0.14]
            print("[tick] odd", len(odd), flush=True)
            for v in odd[:12]:
                print("[tick]  ", tuple(round(c, 3) for c in v.co), [(gn[x.group], round(x.weight, 2)) for x in v.groups], flush=True)
            xs = sorted(g.data.vertices, key=lambda v: v.co.x)
            print("[tick] x range", round(xs[0].co.x, 3), round(xs[-1].co.x, 3), flush=True)
        for p in g.data.polygons:
            p.use_smooth = True
        if os.environ.get("EXTRAS", "1") == "1":
            K.names = [v.name for v in hi.vertex_groups]
            L["add_extras"](K, g, r)
        bones = {b.name for b in rig.data.bones}
        for v in list(g.vertex_groups):
            if v.name not in bones:
                g.vertex_groups.remove(v)
        bpy.ops.object.select_all(action="DESELECT")
        g.select_set(True)
        bpy.context.view_layer.objects.active = g
        bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
        am = g.modifiers.new("Armature", "ARMATURE")
        am.object = rig
        g.parent = rig
        g.matrix_parent_inverse = rig.matrix_world.inverted()
        bpy.context.view_layer.update()
        res = gm.penetration(g, hi) if os.environ.get("PEN") else {}   # 1.35M rays on the original: minutes
        lap("garment " + name)
        print("[tick] garment", name, {"stray_weights": stray, "faces": len(g.data.polygons), **{k: res[k] for k in res if k in ("poke_verts", "covered_verts", "poke_max_m")}}, flush=True)
        out.append(g)
    return out


# how far out a garment's fight copy sits over the others it overlaps (skin
# out: trousers, then the top over their waistband and the boots over their
# hem; at the same ease the two fought for the pixels: dark specks)
LAYER = {"torso": 0.006, "boots": 0.004}


def built_weights(ob):
    """The fight garment's cloth takes the 5k body's own skin weights (the
    nearest point of it, interpolated): with the original's, the two bent
    apart in the fight's idle and the body came through (the green at the
    back, the knee guards). A vertex the arm leads (a sleeve) looks at all of
    the body; the rest, not at the arm's skin (the hands rest on the thighs,
    the woman's arm against her side)."""
    verts, tris, vw, no_arm, keep = BODY["built_w"]
    full = BODY["built"]
    names = {x.index: x.name for x in ob.vertex_groups}
    me = ob.data
    cloth = set()
    for p in me.polygons:
        if me.materials[p.material_index].name.startswith("cloth_"):
            cloth.update(p.vertices)
    done = 0
    for i in cloth:
        v = me.vertices[i]
        lead = names[max(v.groups, key=lambda x: x.weight).group].split(".")[0] if v.groups else ""
        sleeve = lead in ("upper_arm", "forearm", "hand")
        p, _, fi, _ = (full if sleeve else no_arm).find_nearest(v.co)
        if fi is None:
            continue
        t = tris[fi if sleeve else keep[fi]]
        a, b, c = (verts[k] for k in t)
        v0, v1, v2 = b - a, c - a, p - a
        d00, d01, d11 = v0.dot(v0), v0.dot(v1), v1.dot(v1)
        d20, d21 = v2.dot(v0), v2.dot(v1)
        den = d00 * d11 - d01 * d01 or 1e-12
        wb = (d11 * d20 - d01 * d21) / den
        wc = (d00 * d21 - d01 * d20) / den
        w = {}
        for k, f in zip(t, (1.0 - wb - wc, wb, wc)):
            for n, x in vw[k].items():
                w[n] = w.get(n, 0.0) + max(f, 0.0) * x
        top = sorted(w.items(), key=lambda kv: -kv[1])[:4]
        tot = sum(x for _, x in top) or 1.0
        for x in list(v.groups):
            ob.vertex_groups[x.group].remove([i])
        for n, x in top:
            if x <= 0.0:
                continue
            vg = ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)
            vg.add([i], x / tot, "REPLACE")
        done += 1
    return done


def export_combat(g, rig, path, budget, kind, low=None, under=()):
    """S55c: the garment for the fight's 5k figure, from this one in the rest
    pose: on the same skeleton (meshy_fighter's steps build the 5k figure the
    same way), out over the garments it overlaps (LAYER), without the inside
    (the game draws a garment's cloth on both sides: toon_two.gdshader;
    LINING=1 lines it along its edges instead, BAND), its flat faces merged up to a colour edge (so the edges stay as sharpen cut them,
    not in teeth as a collapse leaves them) until it fits `budget` triangles
    with its extras; the 5k garments' format (coach_garment.py): flat
    cloth_<hex> colours, no UVs, skinned, Y up."""
    ob = g.copy()
    ob.data = g.data.copy()
    bpy.context.scene.collection.objects.link(ob)
    for md in list(ob.modifiers):
        ob.modifiers.remove(md)
    n0 = ONE[g.name]
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    # the inside: solidify's copy, n0..2*n0 (the extras, joined after, follow it)
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in range(n0, min(2 * n0, len(bm.verts)))], context="VERTS")
    bm.faces.ensure_lookup_table()
    cloth = [f for f in bm.faces if ob.data.materials[f.material_index].name.startswith("cloth_")]
    extra = len(bm.faces) - len(cloth)
    thick = os.environ.get("LINING") == "1"   # off: the cloth is drawn on both sides (toon_two.gdshader)
    th = float(os.environ.get("THICK", "0.0025"))
    lift = LAYER.get(kind, 0.0)
    if lift:
        bm.normal_update()
        for v in {v for f in cloth for v in f.verts}:
            v.co += v.normal * lift
    band = float(os.environ.get("BAND", "0.04"))
    target = int((budget - extra) * (0.6 if thick else 1.0))
    angle = 2.0
    while True:
        b2 = bm.copy()
        cf = [f for f in b2.faces if ob.data.materials[f.material_index].name.startswith("cloth_")]
        bmesh.ops.dissolve_limit(b2, angle_limit=math.radians(angle), use_dissolve_boundaries=False,
                                 verts=list({v for f in cf for v in f.verts}), edges=list({e for f in cf for e in f.edges}),
                                 delimit={"MATERIAL"})
        # ear clipping: the default cut some concave merged faces into
        # flipped triangles (holes)
        bmesh.ops.triangulate(b2, faces=b2.faces[:], quad_method="BEAUTY", ngon_method="EAR_CLIP")
        t = sum(1 for f in b2.faces if ob.data.materials[f.material_index].name.startswith("cloth_"))
        if t <= target or angle >= float(os.environ.get("MERGE_DEG", "5")):
            break
        b2.free()
        angle *= 1.4
    bm.free()
    b2.to_mesh(ob.data)
    b2.free()
    if t > target:
        # still over (many colour patches): a collapse of the cloth inside its
        # colours only (a vertex on a colour edge or the open edge stays)
        me = ob.data
        mats = {}
        for p in me.polygons:
            for i in p.vertices:
                mats.setdefault(i, set()).add(p.material_index)
        bme = bmesh.new()
        bme.from_mesh(me)
        rim = {v.index for v in bme.verts if v.is_boundary}
        bme.free()
        free = [i for i, ms in mats.items() if len(ms) == 1 and i not in rim
                and me.materials[next(iter(ms))].name.startswith("cloth_")]
        vg = ob.vertex_groups.new(name="_dec")
        vg.add(free, 1.0, "REPLACE")
        dec = ob.modifiers.new("dec", "DECIMATE")
        dec.ratio = (target + extra) / (t + extra)
        dec.vertex_group = "_dec"
        with bpy.context.temp_override(object=ob, active_object=ob):
            bpy.ops.object.modifier_apply(modifier="dec")
        ob.vertex_groups.remove(ob.vertex_groups["_dec"])
    # merged flat faces cut corners on the curves: none left nearer the
    # skin than most of the ease (the 5k body's skin came through)
    me = ob.data
    keep_off = float(os.environ.get("EASE", "0.006")) * 0.8 + lift
    pushed = 0
    # off the original and off the fight's 5k body as the game has it (`low`,
    # <built.glb>: a reduction, it stands out of the original by a few mm in
    # places: a belt, the knee guards)
    bodies = [(BODY["rest"], keep_off)] + ([(low, keep_off)] if low is not None else []) + \
        [(u, float(os.environ.get("OVER", "0.012"))) for u in under]   # and off the trousers it goes over (at 6 mm their waistband still came through)
    for p in me.polygons:
        if not me.materials[p.material_index].name.startswith("cloth_"):
            continue
        for i in p.vertices:
            v = me.vertices[i]
            for b, off in bodies:
                hit = b.find_nearest(v.co)
                if hit[0] is None or (v.co - hit[0]).length > 0.05:
                    continue
                d = (v.co - hit[0]).dot(hit[1])
                if d < off:
                    v.co += hit[1] * (off - d)
                    pushed += 1
    if os.environ.get("DEBUG_MW"):
        print("[mw] ob", [list(map(lambda x: round(x, 3), r)) for r in ob.matrix_world], "rig", [list(map(lambda x: round(x, 3), r)) for r in rig.matrix_world], flush=True)
    rew = built_weights(ob) if os.environ.get("BUILT_WEIGHTS", "1") == "1" else 0
    for p in ob.data.polygons:
        p.use_smooth = True
    if thick and th > 0:
        # the lining: the cloth within BAND of its edges, again, th inside,
        # facing in (deeper in no one sees the inside)
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.normal_update()
        dist = {v: 0.0 for v in bm.verts if v.is_boundary}
        todo = list(dist)
        while todo:
            nxt = []
            for v in todo:
                for e in v.link_edges:
                    w = e.other_vert(v)
                    d = dist[v] + e.calc_length()
                    if d < band and d < dist.get(w, 9.0):
                        dist[w] = d
                        nxt.append(w)
            todo = nxt
        faces = [f for f in bm.faces if ob.data.materials[f.material_index].name.startswith("cloth_")
                 and all(v in dist for v in f.verts)]
        dup = bmesh.ops.duplicate(bm, geom=faces)
        nv = [x for x in dup["geom"] if isinstance(x, bmesh.types.BMVert)]
        nf = [x for x in dup["geom"] if isinstance(x, bmesh.types.BMFace)]
        for v in nv:
            v.co -= v.normal * th
        bmesh.ops.reverse_faces(bm, faces=nf)
        bm.to_mesh(ob.data)
        bm.free()
    t = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    ob.parent = rig
    am = ob.modifiers.new("rig", "ARMATURE")
    am.object = rig
    select_only([ob, rig])
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True,
                              export_animations=False, export_def_bones=False, export_yup=True,
                              export_texcoords=False)
    lo = ob.data
    lo.calc_loop_triangles()
    mine = BVHTree.FromPolygons([ob.matrix_world @ v.co for v in lo.vertices], [tuple(t.vertices) for t in lo.loop_triangles])
    print("[tick] combat", g.name, {"tris": t, "angle": round(angle, 1), "extras_tris": extra, "pushed": pushed, "reweighted": rew,
                                    "kb": os.path.getsize(path) // 1024}, flush=True)
    bpy.data.objects.remove(ob)
    return mine


def posed_hide(hi, g):
    """In the menu pose (both posed now): the original's skin that comes out
    through the cloth (the male's shoulder pads at the armpit, the arm
    lowered) is hidden too, if it is not right at the cloth's edge."""
    from mathutils.bvhtree import BVHTree
    from mathutils.kdtree import KDTree
    me = hi.data
    gm_ = g.data
    gm_.calc_loop_triangles()
    mw = g.matrix_world
    pts = [mw @ v.co for v in gm_.vertices]
    cloth = BVHTree.FromPolygons(pts, [tuple(lt.vertices) for lt in gm_.loop_triangles])
    rim = [mw @ gm_.vertices[i].co for i in RIM[g.name]]
    kd = KDTree(len(rim))
    for i, p in enumerate(rim):
        kd.insert(p, i)
    kd.balance()
    cand = CAND[g.name]
    hid = HIDE[g.name]
    edge = float(os.environ.get("POKE_EDGE", "0.004"))
    add = []
    gname = {vg.index: vg.name for vg in hi.vertex_groups}
    for v in me.vertices:
        if v.index not in cand or v.index in hid:
            continue
        bones = [x for x in v.groups if not gname[x.group].startswith(("Cand_", "Hidden_", "G_"))]
        if bones and gname[max(bones, key=lambda x: x.weight).group].split(".")[0] in ("upper_arm", "forearm", "hand"):
            continue   # the arm with the cloth behind it is in front of it, not through it
        if cloth.ray_cast(v.co - v.normal * 0.0005, -v.normal, float(os.environ.get("POKE_RANGE", "0.03")))[0] is None:
            continue
        if kd.find(v.co)[2] < edge:
            continue
        add.append(v.index)
    hid.update(add)
    # and back: skin hidden in the rest pose that no cloth covers once posed
    # (the male's side under the sleeve, bared where the arm came down: the
    # hole's sawtooth edge showed black between arm and chest)
    # and the arm's own skin that only the chest's cloth faces (its inside,
    # hanging by the chest: hidden in the rest pose, a sawtooth edge on the
    # arm below the sleeve)
    reach = float(os.environ.get("BARE_RANGE", "0.05"))
    gg = {x.index: x.name for x in g.vertex_groups}
    def on_arm(name):
        return name.split(".")[0] in ("upper_arm", "forearm", "hand")
    vlead = [on_arm(gg[max(v.groups, key=lambda x: x.weight).group]) if v.groups else False for v in gm_.vertices]
    tri_arm = [vlead[lt.vertices[0]] for lt in gm_.loop_triangles]
    back = []
    for i in hid:
        if i in add:
            continue
        v = me.vertices[i]
        if cloth.ray_cast(v.co - v.normal * 0.0005, -v.normal, 0.01)[0] is not None:
            continue   # cloth inside it: it would poke through
        hit = cloth.ray_cast(v.co + v.normal * 0.0005, v.normal, reach)
        if hit[0] is None or (on_arm(DOM[i]) and not tri_arm[hit[2]]):
            back.append(i)
    hid.difference_update(back)
    print("[tick] posed poke hidden", g.name, len(add), "bared again", len(back), flush=True)


def export_body(hi, gone, path):
    """The posed original without the vertices in `gone`, to `path`."""
    me = hi.data.copy()
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in gone], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(os.path.basename(path).split(".")[0], me)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = hi.matrix_world
    select_only([ob])
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True,
                              export_animations=False, export_skins=False, export_yup=True,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False,
                              export_image_format="AUTO")
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    print("[tick] body", os.path.basename(path), {"hidden": len(gone)}, flush=True)


def menu_pose(rig, act, frame):
    """The clip's pose at `frame`, read off its curves (assigning the action
    and setting the frame left the last clip's last pose on the bones)."""
    from bpy_extras import anim_utils
    for t in rig.animation_data.nla_tracks:
        t.mute = True
    rig.animation_data.action = None
    cb = anim_utils.action_get_channelbag_for_slot(act, act.slots[0])
    for fc in cb.fcurves:
        bone = fc.data_path.split('"')[1]
        prop = fc.data_path.rsplit(".", 1)[1]
        getattr(rig.pose.bones[bone], prop)[fc.array_index] = fc.evaluate(frame)
    bpy.context.view_layer.update()


def main():
    ob = mf.load()
    mf.clean(ob)
    lap("load+clean")
    hi = mf.keep_high(ob)
    mf.reduce_clean(ob, hi, int(mf.OPT["tris"]))
    J = mf.find_joints(ob)
    rig = mf.build_armature(mf.bones_from(J))
    mf.skin(ob, rig, J)
    lap("reduce+rig+skin")
    if mf.OPT["lower_arms"]:
        mf.claim_arm_verts(ob, rig)  # the finger tips with the arm, before the original takes the weights
    transfer_weights(ob, hi)
    m = hi.modifiers.new("Armature", "ARMATURE")
    m.object = rig
    if mf.OPT["lower_arms"]:
        mf.lower_arms(ob, rig, J, float(mf.OPT["lower_arms"]), others=(hi,))
    mask_from_built(hi)
    lap("weights+mask")
    garms = hd_garments(hi, rig)
    lap("garments")
    if os.environ.get("COMBAT", "1") == "1":   # rest pose still: the fight's garments
        low = BODY["built"]
        under = []   # the trousers first: the top and the boots go over them
        for g in sorted(garms, key=lambda g: g.name.split("_")[0] not in ("pants", "skirt")):
            kind = g.name.split("_")[0]
            b = export_combat(g, rig, os.path.join(os.path.dirname(os.path.abspath(OUT)), g.name + "_5k.glb"),
                              int(os.environ.get("COMBAT_TRIS", "3400")), kind, low,
                              under if kind in LAYER else ())
            if kind in ("pants", "skirt"):
                under.append(b)
        lap("combat")
    rig_anims.ANKLE = (J["foot.L"].z + J["foot.R"].z) / 2
    rig_anims.TOE = (J["toe.L"].z + J["toe.R"].z) / 2
    rig_anims.OVERHEAD_OUT = float(mf.OPT["overhead_out"])
    rig_anims.MENU_CLIPS = True
    rig_anims.animate(rig)
    menu_pose(rig, bpy.data.actions["menu"], FRAME)
    if os.environ.get("DEBUG"):
        dg = bpy.context.evaluated_depsgraph_get()
        for g in garms:
            ev = g.evaluated_get(dg).data
            gn = {vg.index: vg.name for vg in g.vertex_groups}
            odd = [i for i, v in enumerate(ev.vertices) if v.co.z < 0.86 and abs(v.co.x) > 0.14]
            print("[tick] posed odd", len(odd), flush=True)
            for i in odd[:10]:
                v = g.data.vertices[i]
                print("[tick]  ", tuple(round(c, 3) for c in v.co), "->", tuple(round(c, 3) for c in ev.vertices[i].co), [(gn[x.group], round(x.weight, 2)) for x in v.groups], flush=True)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = hi
    hi.select_set(True)
    mod = next(m for m in hi.modifiers if m.type == "ARMATURE")
    bpy.ops.object.modifier_apply(modifier=mod.name)
    for g in garms:
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = g
        g.select_set(True)
        for md in list(g.modifiers):
            bpy.ops.object.modifier_apply(modifier=md.name)
        posed_hide(hi, g)
    lap("posed")
    hi.vertex_groups.clear()
    for p in hi.data.polygons:
        p.use_smooth = True
    os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
    # S55a: each garment with its own body (the original without what that
    # garment hides), and OUT with what all of them hide
    for name in [g.name for g in garms] + [None]:
        gone = HIDE[name] if name else set().union(*HIDE.values())
        export_body(hi, gone, os.path.join(os.path.dirname(OUT), name + "_body.glb") if name else OUT)
    for g in garms:
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = g
        g.select_set(True)
        g.vertex_groups.clear()
        mw = g.matrix_world.copy()
        g.parent = None
        g.matrix_world = mw
        bpy.ops.export_scene.gltf(filepath=os.path.join(os.path.dirname(OUT), g.name + ".glb"), export_format="GLB",
                                  use_selection=True, export_animations=False, export_skins=False, export_yup=True)
        print("[tick] exported", g.name, len(g.data.polygons), flush=True)
    lap("exported")
    mf.LOG["glb_kb"] = round(os.path.getsize(OUT) / 1024)
    print("[coach_hd_pose] " + OUT + " " + str(mf.LOG))


main()
