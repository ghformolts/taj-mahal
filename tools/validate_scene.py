"""Reopen validation: geometry integrity, assets, coverage and construction states."""
import bpy,json,math,pathlib
r=pathlib.Path(__file__).resolve().parents[1];s=bpy.context.scene
assert s.render.fps==24 and s.frame_end==2880
assert len(s.timeline_markers)==11
bad=[]
for m in bpy.data.meshes:
    if any(not all(math.isfinite(v) for v in p.co) for p in m.vertices):bad.append(m.name)
assert not bad,bad
assert not [i.filepath for i in bpy.data.images if i.source=='FILE' and not i.packed_file and not pathlib.Path(bpy.path.abspath(i.filepath)).exists()]
rigs=json.loads((r/'evidence'/'camera-rigs.json').read_text())
for rig in rigs:
    for end in ('start','end'):
        s.frame_set(rig[end+'_frame'])
        assert s.camera.name==rig['shot']+' / '+rig['title']
        assert abs(s.camera.data.lens-rig['lens_mm'])<.001
        assert all(abs(a-b)<.001 for a,b in zip(s.camera.location,rig['position_'+end+'_m']))
states=[]
for f in [1,241,721,1441,1921,2401,2600,2880]:
    s.frame_set(f)
    states.append({'frame':f,'camera':s.camera.name,'visible_meshes':sum(o.type=='MESH' and not o.hide_render for o in s.objects)})
assert states[0]['visible_meshes']<states[-1]['visible_meshes']
s.frame_set(2600)
assert all(o.hide_render for o in bpy.data.collections['13 / Worksite interpretation'].objects)
result={'status':'passed','finite_geometry':True,'external_images_missing':0,'camera_endpoint_checks':len(rigs)*2,'construction_states':states}
(r/'evidence'/'validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
