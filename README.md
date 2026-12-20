# ephemeral.team

Source for the [Ephemeral Team Project Portal](https://ephemeral.team/).

Static HTML and CSS. The portal uses the same Carbon-inspired layout, IBM Plex type and Mackes-Carbon icons as [matthewmackes.com](https://matthewmackes.com/).

## Local preview

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000

## Pages

- `index.html` — the Project Portal
- `1994.html`, `pedal.html`, `map2.html`, `midi-matrix.html` — Audio
- `mde-construct.html`, `browser-stack.html`, `fedora-ws-setup.html`, `mackescode.html`, `kdeconnect.html` — Systems

Each details page has a left project tree, a gallery, and a document repository under `repo/`.
Refresh those copies with `python3 tools/sync-project-repos.py`.
