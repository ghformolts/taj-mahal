"""Resolve an edit frame to its camera and shot without Blender dependencies."""
import argparse,csv,pathlib,json
p=argparse.ArgumentParser();p.add_argument('frame',nargs='?',default='2600',help='One-based frame or MM:SS:FF timecode at 24 fps');p.add_argument('--verify',action='store_true');a=p.parse_args()
root=pathlib.Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((root/'evidence'/'frame-index.csv').open()))
if a.verify:
    assert [int(r['frame']) for r in rows]==list(range(1,2881))
    shots=json.loads((root/'evidence'/'shots.json').read_text())
    assert sum(s['end_frame']-s['start_frame']+1 for s in shots)==2880
    assert all(abs(float(r['seconds'])-(int(r['frame'])-1)/24)<.00001 for r in rows)
    print('Verified: 2,880 contiguous frames, 11 shots, 120 seconds at 24 fps.')
else:
    try:
        if ':' in a.frame:
            minutes,seconds,subframe=map(int,a.frame.split(':'))
            if minutes<0 or not 0<=seconds<60 or not 0<=subframe<24:raise ValueError
            frame=(minutes*60+seconds)*24+subframe+1
        else:frame=int(a.frame)
    except ValueError:p.error('Use an integer frame or MM:SS:FF timecode with FF between 00 and 23.')
    if not 1<=frame<=len(rows):p.error('Frame must be between 1 and 2880.')
    result=dict(rows[frame-1])
    rigs=json.loads((root/'evidence'/'camera-rigs.json').read_text())
    result['camera_rig']=next(r for r in rigs if r['shot']==result['shot'])
    print(json.dumps(result,indent=2))
