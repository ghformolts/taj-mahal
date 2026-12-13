"""Finish the 2,880-frame film with an original synthetic sound bed and titles.

Requires Python 3 and FFmpeg on PATH; no Python packages or downloaded media.
Run from any directory: python3 work/finish.py
"""
import array
import hashlib
import json
import math
import pathlib
import random
import shutil
import struct
import subprocess
import wave

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'output'
ASSETS = ROOT / 'docs' / 'assets'
OUT.mkdir(exist_ok=True)
ASSETS.mkdir(exist_ok=True)
FPS, FRAMES, RATE = 24, 2880, 24000
shots = json.loads((ROOT / 'evidence/shots.json').read_text())

# Validate frame dimensions before producing a misleading partial film.
for frame in range(1, FRAMES + 1):
    path = ROOT / f'renders/frames/{frame:04d}.png'
    with path.open('rb') as f:
        header = f.read(24)
    assert header[:8] == b'\x89PNG\r\n\x1a\n', path
    assert struct.unpack('>II', header[16:24]) == (1280, 720), path

# A restrained electronic drone with sparse bell tones. This is original
# synthesis, not an archival recording or a representation of Mughal music.
random.seed(1632)
samples = array.array('h')
notes = [146.832, 174.614, 220.0, 261.626, 293.665, 349.228]
air = 0.0
for i in range(RATE * 120):
    t = i / RATE
    fade = min(1, t / 4, (120 - t) / 5)
    air = .985 * air + .015 * random.uniform(-1, 1)
    drone = .045 * math.sin(math.tau * 73.416 * t)
    drone += .022 * math.sin(math.tau * 110 * t + .3 * math.sin(t * .12))
    drone += .014 * math.sin(math.tau * 146.832 * t)
    beat = int(t / 5)
    age = t % 5
    freq = notes[(beat * 5 + beat // 6) % len(notes)]
    envelope = (1 - math.exp(-age * 12)) * math.exp(-age * .75)
    bell = .05 * envelope * (math.sin(math.tau * freq * t) + .22 * math.sin(math.tau * freq * 2.001 * t))
    value = (drone + bell + .09 * air) * max(0, fade)
    pan = .18 * math.sin(t * .13)
    samples.extend((int(32767 * value * (1-pan)), int(32767 * value * (1+pan))))
with wave.open(str(OUT / 'score.wav'), 'wb') as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(RATE)
    f.writeframes(samples.tobytes())

metadata = [';FFMETADATA1', 'title=Taj Mahal - A Monument Takes Shape',
            'comment=Independent architectural reconstruction study. Construction choreography is interpretive.']
for shot in shots:
    metadata += ['[CHAPTER]', 'TIMEBASE=1/1000',
                 f'START={shot["start_seconds"]*1000}', f'END={shot["end_seconds"]*1000}',
                 f'title={shot["title"]}']
(OUT / 'chapters.txt').write_text('\n'.join(metadata)+'\n')

filters = ['fade=t=in:st=0:d=1', 'fade=t=out:st=118:d=2']
def title(name, text, x, y, size, start, end, serif=False):
    (OUT / (name+'.txt')).write_text(text)
    font = 'serif' if serif else 'sans-serif'
    filters.append(f"drawtext=font='{font}':textfile=output/{name}.txt:fontcolor=white:fontsize={size}:x={x}:y={y}:shadowcolor=black@0.6:shadowx=1:shadowy=2:enable='between(t,{start},{end})'")

filters.append("drawbox=x=0:y=0:w=iw:h=ih:color=black@0.22:t=fill:enable='between(t,0,6)'")
title('opening-kicker', 'AGRA, INDIA  /  1632–1653', 58, 430, 17, 1, 6)
title('opening-title', 'Taj Mahal', 54, 463, 72, 1, 6, True)
title('opening-subtitle', 'A MONUMENT TAKES SHAPE', 58, 556, 21, 1, 6)
title('opening-note', 'An architectural reconstruction study', 58, 596, 16, 1, 6)
for shot in shots[1:]:
    start = shot['start_seconds'] + .2
    end = min(shot['end_seconds']-.3, start+3.4)
    filters.append(f"drawbox=x=42:y=44:w=600:h=78:color=black@0.38:t=fill:enable='between(t,{start},{end})'")
    title('shot-'+shot['id'], shot['id']+'  /  '+shot['title'], 60, 65, 26, start, end)
title('end-title', 'TAJ MAHAL  /  A MONUMENT TAKES SHAPE', 52, 584, 23, 115.5, 119)
title('end-note', 'Documented dimensions. Interpreted construction. Open Blender source.', 52, 624, 16, 115.5, 119)
(OUT / 'filters.txt').write_text(','.join(filters))
film = ASSETS / 'taj-mahal.mp4'
command = ['ffmpeg','-hide_banner','-y','-framerate','24','-start_number','1',
           '-i','renders/frames/%04d.png','-i','output/score.wav','-i','output/chapters.txt',
           '-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2',
           '-filter_script:v','output/filters.txt','-c:v','libx264','-preset','slow',
           '-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k',
           '-t','120','-movflags','+faststart',str(film)]
subprocess.run(command,cwd=ROOT,check=True)

for frame, name in [(850,'masonry'), (1500,'dome'), (2190,'complex'), (2600,'hero'), (2800,'river')]:
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',
                    str(ROOT/f'renders/frames/{frame:04d}.png'),'-q:v','2',str(ASSETS/(name+'.jpg'))],check=True)

probe = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(film)]))
video = next(s for s in probe['streams'] if s['codec_type']=='video')
assert int(video['nb_frames']) == FRAMES
assert video['width']==1280 and video['height']==720 and video['r_frame_rate']=='24/1'
assert abs(float(probe['format']['duration'])-120)<.1
summary = {'status':'passed','frames':FRAMES,'duration_seconds':120,'fps':FPS,
           'width':1280,'height':720,'native_rendered_frames':FRAMES,
           'interpolated_frames':0,'engine':'EEVEE','render_samples':12,
           'sound':'Original procedural synthesis, 24 kHz stereo; encoded AAC',
           'file':'docs/assets/taj-mahal.mp4','bytes':film.stat().st_size,
           'sha256':hashlib.sha256(film.read_bytes()).hexdigest()}
(ROOT/'evidence/film.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
