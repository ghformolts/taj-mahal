# Taj Mahal · A Monument Takes Shape

**From the Yamuna riverbank to the marble dome.** An open Blender reconstruction of the Taj Mahal's construction, framed by the years 1632–1653.

![The completed model, viewed along the garden axis](docs/assets/hero.png)

[Watch & explore](https://ghformolts.github.io/taj-mahal/) · [Open the Blender scene](blender/Taj_Mahal.blend) · [Research and uncertainty](research/README.md) · [Frame index](evidence/frame-index.csv)

Blender 5.3.1 · EEVEE · 1280 × 720 · 24 fps · 11 shots · 2,880 frames · 2 minutes

## Release status

**v0.1 — architectural reconstruction study.** The editable scene and full procedural build are available. Film rendering is in progress; the finished video and render verification will be added to this release when complete.

This first version establishes the architectural massing, a staged build and a reproducible film pipeline. It is stylized, with simplified detail. It is not yet the photoreal, extensively measured reconstruction that a larger research and modelling effort could produce.

## Inside the project

- **Editable geometry:** mausoleum, dome, roof pavilions, four minarets, mosque, jawab, gateway, garden axes and riverfront setting.
- **Construction sequence:** masonry courses and dome rings appear over time, with illustrative timber scaffolding, hoists and posed workers.
- **Camera animation:** eleven 3D camera moves, bound to timeline markers in the same `.blend` file.
- **Traceable frames:** every frame maps to a shot and camera. Render receipts record frame number, dimensions, sample count and elapsed render time.
- **Research register:** source URLs, inspection status, adopted dimensions, disagreements and known omissions.

All model geometry and materials were authored procedurally for this project. The scene has no external texture, mesh or audio dependencies. The film's sound bed is original synthesis.

## Rebuild the film

Install Blender 5.3.1, Python 3 and FFmpeg. The scripts use Blender's bundled Python or the standard library; no Python packages or API keys are required. Commands below run from the repository root.

```sh
# Build the complete editable scene from source.
blender -b --python work/build.py

# Check saved geometry, assets, construction states and camera coverage.
blender -b blender/Taj_Mahal.blend --python tools/validate_scene.py
python3 tools/frame.py --verify

# Render eleven representative stills.
blender -b blender/Taj_Mahal.blend --python work/render.py -- --stills

# Render the full native 24 fps sequence, then add titles and sound.
blender -b blender/Taj_Mahal.blend --python work/render.py -- --start 1 --end 2880 --samples 12
python3 work/finish.py
```

The full film renders to `docs/assets/taj-mahal.mp4`. Intermediate PNGs and audio are excluded from Git. Rendering resumes by skipping existing PNGs: move or remove the relevant frames after changing the scene or render settings. A full render can take tens of minutes or longer depending on hardware. The Blender build replaces the generated scene file, so save manual modelling changes under another name first.

For a single frame's camera record:

```sh
python3 tools/frame.py 2600
python3 tools/frame.py 01:36:09
```

Open `blender/Taj_Mahal.blend` in Blender and scrub the 1–2880 timeline. On macOS, `Explore_in_Blender.command` opens it directly. Rendering the current camera uses the actual scene geometry, not a pre-rendered movie inside Blender.

## What the evidence supports

The mausoleum footprint and platform dimensions are based on published conservation text; the silhouette is informed by a published architectural section. Official descriptions support the symmetrical composition, material hierarchy and garden relationship. The broad chronology follows UNESCO's 1632–1648 mausoleum and 1653 completion of associated works.

There is no photographic record of the seventeenth-century construction. The film's detailed build order, workers, scaffolding, riverbank and planting are interpretations. Several heights still need reconciliation; the interior, authentic calligraphy and exact inlay patterns are not reconstructed. Read the [dimension and uncertainty register](research/README.md) before reusing the model as evidence.

## Repository map

| Path | Contents |
| --- | --- |
| `blender/` | Self-contained editable production scene |
| `work/` | Geometry, animation, rendering, titles and sound generation |
| `tools/` | Frame lookup and saved-scene validation |
| `research/` | Source ledger, dimensions and interpretation limits |
| `evidence/` | Geometry counts, camera schedule, frame index and validation receipts |
| `docs/` | Static film viewer and original presentation images |

Run the presentation locally with `python3 -m http.server 8000 --directory docs`, then open `http://localhost:8000`.

## Next modelling pass

Reconcile the drum, finial and minaret measurements against calibrated elevations; replace approximate arches and secondary buildings with measured geometry; develop historically justified garden planting; add accurately sourced ornament and calligraphy; build the interior vault and double-dome structure; improve construction choreography and physically based rendering.

Inspired by the open film-and-evidence format of [krishnerkar/sagrada-familia](https://github.com/krishnerkar/sagrada-familia). See [credits and rights](CREDITS.md). Original code: MIT. Original scene, film, stills and sound: CC BY 4.0. External research materials retain their own rights and are not bundled.
