"""Hash delivered production assets; run after finishing the film."""
import hashlib
import json
import pathlib

root = pathlib.Path(__file__).resolve().parents[1]
files = ['blender/Taj_Mahal.blend','work/build.py','work/render.py','work/finish.py',
         'docs/assets/taj-mahal.mp4','docs/assets/hero.png','evidence/frame-index.csv',
         'evidence/camera-rigs.json','research/sources.json']
records = []
for name in files:
    path = root / name
    records.append({'path':name,'bytes':path.stat().st_size,
                    'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
(root/'evidence/artifacts.json').write_text(json.dumps(records,indent=2)+'\n')
print(f'Hashed {len(records)} delivered production assets.')
