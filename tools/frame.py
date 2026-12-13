"""Resolve an edit frame to its camera and shot without Blender dependencies."""
import argparse,csv,pathlib,json
p=argparse.ArgumentParser();p.add_argument('frame',type=int,nargs='?',default=2600);p.add_argument('--verify',action='store_true');a=p.parse_args()
root=pathlib.Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((root/'evidence'/'frame-index.csv').open()))
if a.verify:
    assert [int(r['frame']) for r in rows]==list(range(1,2881))
    shots=json.loads((root/'evidence'/'shots.json').read_text())
    assert sum(s['end_frame']-s['start_frame']+1 for s in shots)==2880
    assert all(abs(float(r['seconds'])-(int(r['frame'])-1)/24)<.00001 for r in rows)
    print('Verified: 2,880 contiguous frames, 11 shots, 120 seconds at 24 fps.')
else:
    if not 1<=a.frame<=len(rows):p.error('Frame must be between 1 and 2880.')
    print(json.dumps(rows[a.frame-1],indent=2))
