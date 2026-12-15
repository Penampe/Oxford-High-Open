# SPDX-License-Identifier: GPL-3.0-or-later
"""Optional exact-content comparison between two builds on the same system.

Run on a six-scene model with Blender in background mode. Prints hashes
for selected design properties without saving changes. Add -- verify to
compare with the 0.5.0-rc.1 reference below. Other platforms and versions
may differ at floating-point precision. This is not a legal or visual test.
"""
import bpy,json,hashlib,numpy as np,sys

flat=lambda p:[float(v) for row in p for v in row]
def data_key(v):
    if isinstance(v,(str,int,bool,float)):return v
    if hasattr(v,'name'):return v.name
    if v is None:return None
    try:return [data_key(x) for x in v]
    except Exception:return type(v).__name__
def digest(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,allow_nan=False).encode()).hexdigest()
def field(seq,key,cols,fmt='<f4'):
    arr=np.empty(len(seq)*cols,dtype=fmt)
    if len(seq):seq.foreach_get(key,arr)
    return hashlib.sha256(arr.data).hexdigest()
def surface(me):
    entries=[field(me.vertices,'co',3),field(me.edges,'vertices',2,'<i4'),
             field(me.loops,'vertex_index',1,'<i4'),field(me.polygons,'loop_start',1,'<i4'),
             field(me.polygons,'material_index',1,'<i4'),field(me.polygons,'use_smooth',1,'?'),
             [a.name if a else None for a in me.materials]]
    for layer in me.uv_layers:
        entries.append([layer.name,field(layer.uv,'vector',2)])
    return digest(entries)
def nodes(tree):
    if not tree:return ''
    result={}
    for n in tree.nodes:
        settings=[(slot,data_key(getattr(n,slot))) for slot in
                  ('operation','blend_type','data_type','image','projection','extension','distribution',
                   'interpolation','attribute_name','node_tree','space','vector_type','mute','mode')
                  if hasattr(n,slot)]
        sockets=[(p.name,data_key(getattr(p,'default_value',None))) for p in list(n.inputs)+list(n.outputs)]
        ramp=getattr(n,'color_ramp',None)
        palette=[(t.position,list(t.color)) for t in ramp.elements] if ramp else None
        result[n.name]=(n.bl_idname,settings,sockets,palette)
    links=sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in tree.links)
    return digest([result,links])
def animation(a):
    out=[]
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    pts=curve.keyframe_points
                    out.append([curve.data_path,curve.array_index,field(pts,'co',2),
                                field(pts,'handle_left',2),field(pts,'handle_right',2),
                                ''.join(k.interpolation for k in pts)])
    return digest(out)
def animation_id(ob):
    return getattr(getattr(getattr(ob,'animation_data',None),'action',None),'name',None)
def structure(s):
    sounds=[]
    if s.sequence_editor:
        for q in s.sequence_editor.strips:
            sounds.append((q.name,q.sound.name,int(q.frame_final_start),int(q.frame_final_end),q.volume))
    return digest([s.frame_start,s.frame_end,s.render.fps,s.camera.name,s.world.name,
                   sorted(o.name for o in s.objects),
                   [(m.frame,m.name,m.camera.name if m.camera else None)for m in s.timeline_markers],
                   s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,
                   s.cycles.samples,s.cycles.max_bounces,s.cycles.seed,s.cycles.adaptive_threshold,
                   sounds,s.get('Design SHA256')])
for scene in bpy.data.scenes:
    bpy.context.window.scene=scene
    scene.frame_set(1)
out={}
for category,encode in {
 'meshes':surface,
 'objects':lambda o:digest((o.type,flat(o.matrix_world),o.data.name if o.data else None,animation_id(o),
                            o.parent.name if o.parent else None,o.hide_render,o.hide_viewport)),
 'materials':lambda m:digest((list(m.diffuse_color),nodes(m.node_tree))),
 'lights':lambda l:digest((l.type,list(l.color),l.energy,nodes(l.node_tree))),
 'worlds':lambda w:nodes(w.node_tree),
 'cameras':lambda c:digest((c.type,c.shift_x,c.shift_y,c.lens,c.clip_start,c.clip_end,c.sensor_width)),
 'curves':lambda c:digest((c.body,c.font.name,c.align_x,c.align_y,c.size,c.extrude,c.bevel_depth,
                            [m.name if m else None for m in c.materials])),
 'actions':animation,
 'images':lambda i:digest((i.colorspace_settings.name,hashlib.sha256(i.packed_file.data).hexdigest() if i.packed_file else i.name)),
 'sounds':lambda i:hashlib.sha256(i.packed_file.data).hexdigest(),
 'scenes':structure
}.items():
    out[category]={o.name:encode(o) for o in getattr(bpy.data,category)}
    print(category,len(out[category]),digest(out[category]),flush=True)
print('ART_HASH',digest(out))
if '--' in sys.argv and 'verify' in sys.argv[sys.argv.index('--')+1:]:
    reference='ef3532ef418881b8c3c5a11e99fed479cf2f87ce5b102266344419c22853bb43'
    if digest(out)!=reference:
        raise ValueError('Design signature differs. Review the component hashes and platform.')
