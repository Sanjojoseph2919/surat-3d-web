# NH-48: West India Open World (Web / Three.js edition)

A browser game along National Highway 48. Chapter 1 is Heera, a made-up diamond city: drive, walk, and take the metro, trains and flights. Built with Three.js r128. Everything the game needs is inside `index.html`, so it also runs offline.

The Godot PC version lives in its own repository, `surat-3d-godot-pc`.

## Run it

Open `index.html` in a browser, or use a local server, which also lets the game load extra models from `exports/`:

- **VS Code:** right-click `index.html` and choose **Open with Live Server**
- **Python:** run `python -m http.server 8000`, then open <http://localhost:8000>

## Controls

| Key | Action |
|---|---|
| W A S D or arrows | Drive or walk |
| F | Enter or exit the car |
| V | 1st or 3rd person (on foot) |
| M | City map |
| E | Use: tickets, doors, boarding |
| Shift | Run |
| J | Jobs and garage |
| H | Horn |
| G | Full screen |
| Esc | Pause |

Phones and tablets get on-screen buttons.

## Graphics

The game picks a tier from the graphics card. Change it under **Settings**: Ultra-Lite (no graphics card, phones), Balanced (4 GB graphics card) or Ultra (strong graphics card).

## Folders

| Path | Contents |
|---|---|
| `index.html` | The complete game |
| `exports/` | Draco-compressed `.glb` models and `manifest.json`, the list of extra models to load |
| `previews/` | Stand-alone model viewers |
| `tools/build.py` | Makes the zips for itch.io, CrazyGames and Poki in `dist/`; see `RELEASE.md` |
| `tools/export_glb.py` | Blender script that exports models and updates the manifest |

## Names

Most cities, roads, shops and companies in this game are made up. GSRTC and HP are used only as signs in the city; this game is not made, paid for or approved by them.
