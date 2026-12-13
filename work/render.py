"""Render shots or a full frame sequence from the saved Blender scene.
blender -b blender/Taj_Mahal.blend --python work/render.py -- --stills
blender -b blender/Taj_Mahal.blend --python work/render.py -- --start 1 --end 2880 --step 1
"""
import bpy,sys,pathlib,json,time,argparse
ROOT=pathlib.Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--stills',action='store_true');p.add_argument('--start',type=int,default=1);p.add_argument('--end',type=int,default=2880);p.add_argument('--step',type=int,default=1);p.add_argument('--scale',type=int,default=100);p.add_argument('--samples',type=int,default=16)
p.add_argument('--force',action='store_true',help='Replace existing rendered frames')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
s=bpy.context.scene;s.render.resolution_percentage=args.scale
s.eevee.taa_render_samples=args.samples;s.render.use_persistent_data=True
folder=ROOT/'renders'/('stills' if args.stills else 'frames');folder.mkdir(parents=True,exist_ok=True)
frames=[120,430,850,1100,1500,1770,1980,2190,2400,2600,2800] if args.stills else range(args.start,args.end+1,args.step)
records=[]
for frame in frames:
    path=folder/f'{frame:04}.png'
    if path.exists() and not args.force:continue
    t=time.monotonic();s.frame_set(frame);s.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    record={'frame':frame,'camera':s.camera.name,'seconds_to_render':round(time.monotonic()-t,3),'path':str(path.relative_to(ROOT)),'resolution':[int(s.render.resolution_x*args.scale/100),int(s.render.resolution_y*args.scale/100)],'samples':args.samples}
    records.append(record)
    with (ROOT/'evidence'/'renders.jsonl').open('a') as f:f.write(json.dumps(record)+'\n')
    print('RENDERED',json.dumps(record),flush=True)
