"""Game clothing from a body: extract a region as a garment shell (ease offset + thickness), copy the
body's skin weights so it deforms with the rig, mask the body faces it hides, optionally drape it with
a cloth sim for folds, copy body shape keys as matching garment keys (--morphs), and measure body poke-through in the current pose.

Region: a body vertex group (--group) or a world Z band (--zmin/--zmax). Weights: Data Transfer
(nearest face, interpolated) from the body, limited to --max-influences and normalized, plus the
body's Armature modifier. --hide-body adds a Mask modifier that hides covered body faces (delete them
on export for games). --check measures penetration: body verts in front of the garment's inner
surface, evaluated in the current pose (pose the rig, then check).
Usage:
  blender -b f.blend -P garment.py -- --body Body (--group Torso | --zmin 1.0 --zmax 1.5) [--name Shirt]
      [--offset 0.008] [--thickness 0.003] [--subdiv 0] [--max-influences 4] [--hide-body]
      [--drape 0] [--morphs] [--save out.blend]
      [--weld] [--fit 8000 [--fit-passes 60]] [--drop-bones hand forearm] [--orient-out] [--hide-inset 0.015]
  blender -b f.blend -P garment.py -- --check Shirt --body Body
  MCP: import garment; print(garment.run(body="Body", zmin=1.0, zmax=1.5, name="Shirt", hide_body=True))
"""
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
import _bpyx as bx  # noqa: E402


def _region(body, group, zmin, zmax):
    me = body.data
    if group:
        if group not in body.vertex_groups:
            raise KeyError(f"vertex group {group!r} not on {body.name}")
        gi = body.vertex_groups[group].index
        return {v.index for v in me.vertices if any(g.group == gi and g.weight > 0.5 for g in v.groups)}
    if zmin is None or zmax is None:
        raise ValueError("give --group or both --zmin and --zmax")
    mw = body.matrix_world
    return {v.index for v in me.vertices if zmin <= (mw @ v.co).z <= zmax}


def _shell(body, verts, name, offset, weld=False):
    """Copy the region's faces in world space and push them out along the vertex normals.
    weld: merge verts split at UV seams first (glTF/AI/scan bodies), or the seams open as cracks."""
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bm.transform(body.matrix_world)
    drop = [f for f in bm.faces if not all(v.index in verts for v in f.verts)]
    bmesh.ops.delete(bm, geom=drop, context="FACES")
    if weld:
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * offset
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.get(name)
    if ob is None:
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
    else:
        ob.data = me
    ob.matrix_world.identity()
    return ob


def _transfer_weights(garment, body, max_inf):
    for vg in body.vertex_groups:
        if vg.name not in garment.vertex_groups:
            garment.vertex_groups.new(name=vg.name)
    dt = garment.modifiers.new("Weights", "DATA_TRANSFER")
    dt.object, dt.use_object_transform = body, True
    dt.use_vert_data, dt.data_types_verts = True, {"VGROUP_WEIGHTS"}
    dt.vert_mapping = "POLYINTERP_NEAREST"
    dt.layers_vgroup_select_src, dt.layers_vgroup_select_dst = "ALL", "NAME"
    bx.select_only([garment])
    with bpy.context.temp_override(object=garment, active_object=garment):
        bpy.ops.object.modifier_move_to_index(modifier=dt.name, index=0)
        bpy.ops.object.modifier_apply(modifier=dt.name)
        bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=max_inf)
        bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
        bpy.ops.object.vertex_group_clean(group_select_mode="ALL", limit=0.001)


def _hide_body(body, verts, name, inset=1):
    """Vertex group of body verts strictly inside the covered region (shrunk `inset` rings) + Mask."""
    me = body.data
    keep = set(verts)
    for _ in range(inset):  # don't hide the border ring: avoids gaps at cuffs/collars
        border = {v for e in me.edges for v in e.vertices if (e.vertices[0] in keep) != (e.vertices[1] in keep)}
        keep -= border
    gname = f"Hidden_{name}"
    vg = body.vertex_groups.get(gname) or body.vertex_groups.new(name=gname)
    vg.remove(range(len(me.vertices)))
    vg.add(sorted(keep), 1.0, "REPLACE")
    md = body.modifiers.get(gname) or body.modifiers.new(gname, "MASK")
    md.vertex_group, md.invert_vertex_group = gname, True
    return gname, len(keep)


def _drape(garment, body, frames, pin_frac=0.08):
    """Classic cloth: pin the top band, collide with the body, settle `frames`, apply the result."""
    me = garment.data
    zs = np.array([(garment.matrix_world @ v.co).z for v in me.vertices])
    top = zs.max() - (zs.max() - zs.min()) * pin_frac
    pin = garment.vertex_groups.get("Pin") or garment.vertex_groups.new(name="Pin")
    pin.add([i for i, z in enumerate(zs) if z >= top], 1.0, "REPLACE")
    cl = garment.modifiers.new("Drape", "CLOTH")
    s = cl.settings
    s.quality, s.mass, s.tension_stiffness, s.bending_stiffness = 8, 0.15, 15.0, 0.5  # cotton-ish
    s.vertex_group_mass = "Pin"
    cl.collision_settings.distance_min = 0.003
    cl.collision_settings.use_self_collision = False
    added = body.collision is None or not any(m.type == "COLLISION" for m in body.modifiers)
    if added:
        body.modifiers.new("Collision", "COLLISION")
    body.collision.thickness_outer = 0.003
    sc = bpy.context.scene
    cl.point_cache.frame_start, cl.point_cache.frame_end = sc.frame_current, sc.frame_current + frames
    f0 = sc.frame_current
    for f in range(f0, f0 + frames + 1):
        sc.frame_set(f)
    bx.select_only([garment])
    with bpy.context.temp_override(object=garment, active_object=garment):
        bpy.ops.object.modifier_apply(modifier=cl.name)
    sc.frame_set(f0)
    if added:
        body.modifiers.remove(body.modifiers["Collision"])
    if "Pin" in garment.vertex_groups:  # re-fetch: modifier_apply invalidates the old reference
        garment.vertex_groups.remove(garment.vertex_groups["Pin"])


def transfer_morphs(garment, body):
    """Same-named garment shape key for every body shape key (Surface Deform bound at rest, applied as
    shape key per morph), so engines drive body and garment morphs together."""
    keys = body.data.shape_keys
    if keys is None or len(keys.key_blocks) < 2:
        return []
    arm = next((m.object for m in body.modifiers if m.type == "ARMATURE" and m.object), None)
    prev_pos = arm.data.pose_position if arm else None
    if arm:
        arm.data.pose_position = "REST"
    vals = {kb.name: kb.value for kb in keys.key_blocks}
    for kb in keys.key_blocks:
        kb.value = 0.0
    sd = garment.modifiers.new("FollowBody", "SURFACE_DEFORM")
    sd.target = body
    bx.select_only([garment])
    done = []
    with bpy.context.temp_override(object=garment, active_object=garment):
        bpy.ops.object.modifier_move_to_index(modifier=sd.name, index=0)
        bpy.context.view_layer.update()
        bpy.ops.object.surfacedeform_bind(modifier=sd.name)
        if garment.data.shape_keys is None:
            garment.shape_key_add(name="Basis", from_mix=False)
        for kb in keys.key_blocks[1:]:
            kb.value = 1.0
            bpy.context.view_layer.update()
            bpy.ops.object.modifier_apply_as_shapekey(modifier=sd.name, keep_modifier=True)
            gk = garment.data.shape_keys.key_blocks[-1]
            gk.name, gk.value = kb.name, 0.0  # applied keys come in at 1
            kb.value = 0.0
            done.append(kb.name)
        bpy.ops.object.modifier_remove(modifier=sd.name)
    for kb in keys.key_blocks:
        kb.value = vals[kb.name]
    if arm:
        arm.data.pose_position = prev_pos
    return done


def penetration(garment, body, tol=0.0005, reach=0.1):
    """Body verts (evaluated pose) poking through: casting along the body normal, the garment is hit
    inward (behind the skin) before outward, or sits closer than tol. Verts that hit nothing within
    reach either way aren't covered by this garment (head, hands, legs) and are ignored."""
    dg = bpy.context.evaluated_depsgraph_get()
    ge, be = garment.evaluated_get(dg), body.evaluated_get(dg)
    bme = be.to_mesh()
    try:
        ginv, bmw = garment.matrix_world.inverted(), body.matrix_world
        gdir, nmat = ginv.to_3x3(), bmw.to_3x3().inverted().transposed()
        n_in, worst, covered = 0, 0.0, 0
        for v in bme.vertices:
            p = ginv @ (bmw @ v.co)
            n = (gdir @ (nmat @ v.normal)).normalized()
            hit_o, loc_o, _n, _i = ge.ray_cast(p, n, distance=reach)
            hit_i, loc_i, _n, _i = ge.ray_cast(p, -n, distance=reach)
            d_o = (loc_o - p).length if hit_o else None
            d_i = (loc_i - p).length if hit_i else None
            if d_o is None and d_i is None:
                continue
            covered += 1
            if d_i is not None and (d_o is None or d_i < d_o):
                n_in += 1
                worst = max(worst, d_i)
            elif d_o < tol:
                n_in += 1
        return {"covered_verts": covered, "poke_verts": n_in, "poke_max_m": round(worst, 5)}
    finally:
        be.to_mesh_clear()


def _rim_rings(bm, rings):
    """Graph distance (in edges) of every vert from the open border, capped at rings + 1."""
    d = np.full(len(bm.verts), rings + 1)
    front = [v for v in bm.verts if v.is_boundary]
    for v in front:
        d[v.index] = 0
    for k in range(1, rings + 1):
        nxt = []
        for v in front:
            for e in v.link_edges:
                o = e.other_vert(v)
                if d[o.index] > k:
                    d[o.index] = k
                    nxt.append(o)
        front = nxt
    return d


def _fit(garment, body, offset, faces=8000, passes=60, spring=0.08, spring_in=0.005):
    """Dense bodies (AI/scan, 100k+ faces; muscles, folds, a modelled top): an offset copy traces every
    bump and smoothing barely moves sub-mm faces. Decimate the shell to `faces`, relax it `passes`
    Laplacian steps with a spring to its start (strong `spring` 3 rings from the open edge, which
    otherwise shrinks into the body; weak `spring_in` inside), and every 5 steps push any vert closer
    than `offset` to the body back out along the body's normal. Result: cloth stretched over the bumps."""
    from mathutils.bvhtree import BVHTree
    me = garment.data
    if len(me.polygons) > faces:
        dm = garment.modifiers.new("Fit", "DECIMATE")
        dm.ratio = faces / len(me.polygons)
        bx.select_only([garment])
        with bpy.context.temp_override(object=garment, active_object=garment):
            bpy.ops.object.modifier_move_to_index(modifier=dm.name, index=0)
            bpy.ops.object.modifier_apply(modifier=dm.name)
    bme = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    mw = body.matrix_world
    bme.calc_loop_triangles()
    bvh = BVHTree.FromPolygons([mw @ v.co for v in bme.vertices], [tuple(t.vertices) for t in bme.loop_triangles])
    body.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    gw = garment.matrix_world
    X = np.array([(gw @ v.co)[:] for v in bm.verts])
    E = np.array([(e.verts[0].index, e.verts[1].index) for e in bm.edges]).reshape(-1, 2)
    deg = np.maximum(np.bincount(E.ravel(), minlength=len(X)), 1).astype(float)[:, None]
    k = np.where(_rim_rings(bm, 3) <= 3, spring, spring_in)[:, None]

    def clear(X):
        n = 0
        for i in range(len(X)):
            loc, nrm, _, _ = bvh.find_nearest(Vector(X[i]))
            if loc is not None and (Vector(X[i]) - loc).dot(nrm) < offset:
                X[i] = loc + nrm * offset
                n += 1
        return n
    clear(X)
    home, held = X.copy(), 0
    for step in range(passes):
        S = np.zeros_like(X)
        np.add.at(S, E[:, 0], X[E[:, 1]])
        np.add.at(S, E[:, 1], X[E[:, 0]])
        X = (0.5 * X + 0.5 * S / deg) * (1 - k) + home * k
        if step % 5 == 4 or step == passes - 1:
            held = clear(X)
    inv = gw.inverted()
    for v in bm.verts:
        v.co = inv @ Vector(X[v.index])
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    return {"fit_faces": len(me.polygons), "fit_passes": passes, "fit_held_off_skin": held}


def _drop_bones(garment, prefixes):
    """Remove weights of bones whose name starts with any prefix (trousers near hanging hands take
    hand/forearm weights from a nearest-face transfer: flaps to the hands when the arm moves; a
    sleeveless top should not follow the upper arm). A vert left without weights takes those of the
    nearest vert that still has some."""
    from mathutils.kdtree import KDTree
    names = {g.index: g.name for g in garment.vertex_groups}
    me = garment.data
    gone = 0
    for v in me.vertices:
        drop = [x.group for x in v.groups if names[x.group].startswith(tuple(prefixes))]
        for gi in drop:
            garment.vertex_groups[gi].remove([v.index])
        gone += bool(drop)
    keep = [v for v in me.vertices if v.groups]
    if keep and len(keep) < len(me.vertices):
        kd = KDTree(len(keep))
        for i, v in enumerate(keep):
            kd.insert(v.co, i)
        kd.balance()
        for v in me.vertices:
            if not v.groups:
                for x in keep[kd.find(v.co)[1]].groups:
                    garment.vertex_groups[x.group].add([v.index], x.weight, "REPLACE")
    bx.select_only([garment])
    with bpy.context.temp_override(object=garment, active_object=garment):
        bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
    return gone


def _orient_out(garment, arm):
    """One shell seen from outside: flip every face whose normal points toward the bone that leads it
    (a modelled top lying over the skin, squeezed by _fit, comes out with faces turned in, invisible
    with backface culling). Needs the weights (after the transfer)."""
    bones = {b.name: (arm.matrix_world @ b.head_local, arm.matrix_world @ b.tail_local) for b in arm.data.bones}
    names = {g.index: g.name for g in garment.vertex_groups}
    me, mw = garment.data, garment.matrix_world
    flipped = 0
    bm = bmesh.new()
    bm.from_mesh(me)
    dl = bm.verts.layers.deform.verify()
    for f in bm.faces:
        best, w = None, 0.0
        for v in f.verts:
            for gi, gw in v[dl].items():
                if gw > w and names.get(gi) in bones:
                    best, w = names[gi], gw
        if best is None:
            continue
        a, b = bones[best]
        c = mw @ f.calc_center_median()
        ab = b - a
        t = max(0.0, min(1.0, (c - a).dot(ab) / max(ab.dot(ab), 1e-12)))
        if (mw.to_3x3() @ f.normal).dot(c - (a + ab * t)) < 0:
            f.normal_flip()
            flipped += 1
    bm.to_mesh(me)
    bm.free()
    return flipped


def _hide_body_ray(body, garment, candidates, name, inset=0.015, reach=0.05):
    """Hide the body verts the garment really covers: a ray out along the body normal meets it within
    `reach`, and the vert is at least `inset` from the garment's open edge (with an eased garment the
    gap under the hem shows if the skin right under it is gone). Better than the region shrunk by
    rings on dense meshes, where a ring is half a millimetre."""
    from mathutils.bvhtree import BVHTree
    from mathutils.kdtree import KDTree
    gm_, gw = garment.data, garment.matrix_world
    gm_.calc_loop_triangles()
    pts = [gw @ v.co for v in gm_.vertices]
    cloth = BVHTree.FromPolygons(pts, [tuple(t.vertices) for t in gm_.loop_triangles])
    bm = bmesh.new()
    bm.from_mesh(gm_)
    rim = [gw @ v.co for v in bm.verts if v.is_boundary]
    bm.free()
    kd = KDTree(max(len(rim), 1))
    for i, p in enumerate(rim):
        kd.insert(p, i)
    kd.balance()
    me, bw = body.data, body.matrix_world
    nm = bw.to_3x3().inverted().transposed()
    keep = []
    for i in candidates:
        v = me.vertices[i]
        p, n = bw @ v.co, (nm @ v.normal).normalized()
        if cloth.ray_cast(p + n * 0.0005, n, reach)[0] is None:
            continue
        if rim and kd.find(p)[2] < inset:
            continue
        keep.append(i)
    gname = f"Hidden_{name}"
    vg = body.vertex_groups.get(gname) or body.vertex_groups.new(name=gname)
    vg.remove(range(len(me.vertices)))
    vg.add(keep, 1.0, "REPLACE")
    md = body.modifiers.get(gname) or body.modifiers.new(gname, "MASK")
    md.vertex_group, md.invert_vertex_group = gname, True
    return gname, len(keep)


def run(body=None, group=None, zmin=None, zmax=None, name="Garment", offset=0.008, thickness=0.003, subdiv=0,
        max_influences=4, hide_body=False, drape=0, morphs=False, check=None, weld=False, fit=0,
        fit_passes=60, drop_bones=None, orient_out=False, hide_inset=0.0, **_):
    bx.object_mode()
    if not body:
        raise ValueError("--body is required")
    bod = bpy.data.objects[body]
    if check:
        return {"ok": True, "garment": check, **penetration(bpy.data.objects[check], bod)}
    verts = _region(bod, group, zmin, zmax)
    if not verts:
        raise ValueError("region is empty")
    g = _shell(bod, verts, name, offset, weld=weld or bool(fit))
    res = {"ok": True, "garment": g.name, "region_verts": len(verts), "offset_m": offset, "thickness_m": thickness}
    arm = next((m.object for m in bod.modifiers if m.type == "ARMATURE" and m.object), None)
    if fit:
        res.update(_fit(g, bod, offset, faces=int(fit), passes=int(fit_passes)))
    if bod.vertex_groups:
        _transfer_weights(g, bod, max_influences)
        # the body's own helper groups (regions, masks) are not bones: they would take weight
        if arm is not None:
            for vg in [vg for vg in g.vertex_groups if vg.name not in arm.data.bones]:
                g.vertex_groups.remove(vg)
        res["vertex_groups"] = len(g.vertex_groups)
        if drop_bones:
            res["dropped_bone_verts"] = _drop_bones(g, drop_bones)
    if orient_out and arm is not None and g.vertex_groups:
        res["flipped_faces"] = _orient_out(g, arm)
    if subdiv:
        sd = g.modifiers.new("Subdiv", "SUBSURF")
        sd.levels = sd.render_levels = subdiv
    if drape:
        _drape(g, bod, int(drape))
        res["draped_frames"] = int(drape)
    if morphs:
        res["morphs"] = transfer_morphs(g, bod)
    if thickness > 0:
        so = g.modifiers.new("Thickness", "SOLIDIFY")
        so.thickness, so.offset, so.use_even_offset, so.use_quality_normals = thickness, 1.0, True, True
    if arm is not None:
        am = g.modifiers.new("Armature", "ARMATURE")
        am.object = arm
        g.parent = arm
        g.matrix_parent_inverse = arm.matrix_world.inverted()
        res["armature"] = arm.name
    if hide_body and hide_inset > 0:
        res["hidden_group"], res["hidden_verts"] = _hide_body_ray(bod, g, verts, name, inset=hide_inset)
    elif hide_body:
        res["hidden_group"], res["hidden_verts"] = _hide_body(bod, verts, name)
    bpy.context.view_layer.update()
    res.update(penetration(g, bod))
    if res["poke_verts"]:
        res["warning"] = "body pokes through: raise --offset, smooth the body there, or --hide-body"
    return res


if __name__ == "__main__":
    p = bx.parser(__doc__)
    p.add_argument("--body", required=True)
    p.add_argument("--group", default=None)
    p.add_argument("--zmin", type=float, default=None)
    p.add_argument("--zmax", type=float, default=None)
    p.add_argument("--name", default="Garment")
    p.add_argument("--offset", type=float, default=0.008, help="ease: gap to the skin (m)")
    p.add_argument("--thickness", type=float, default=0.003, help="cloth thickness (m)")
    p.add_argument("--subdiv", type=int, default=0)
    p.add_argument("--max-influences", type=int, default=4)
    p.add_argument("--hide-body", action="store_true")
    p.add_argument("--drape", type=int, default=0, help="cloth-sim frames to settle folds (0 = off)")
    p.add_argument("--morphs", action="store_true", help="copy body shape keys as garment shape keys")
    p.add_argument("--weld", action="store_true", help="merge verts split at UV seams first (glTF/AI bodies)")
    p.add_argument("--fit", type=int, default=0, help="dense bodies: decimate to N faces and relax over the bumps (0 = off)")
    p.add_argument("--fit-passes", type=int, default=60)
    p.add_argument("--drop-bones", nargs="*", default=None, help="bone name prefixes the garment must not follow (hand forearm)")
    p.add_argument("--orient-out", action="store_true", help="flip faces that point toward their bone")
    p.add_argument("--hide-inset", type=float, default=0.0, help="with --hide-body: hide by ray, this far in from the hem (m)")
    p.add_argument("--check", default=None, help="garment to measure against --body")
    p.add_argument("--save", default=None)
    bx.cli(run, p)
