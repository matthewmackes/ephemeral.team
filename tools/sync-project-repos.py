#!/usr/bin/env python3
"""Copy each project's public docs and screenshots into repo/<slug>/."""

from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import markdown
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path("/home/mm/.cache/ephemeral-project-repos")
OUT = ROOT / "repo"

SKIP_DIR_NAMES = {
    ".git",
    ".claude",
    ".codex",
    ".gemini",
    ".github",
    "node_modules",
    "vendor",
    "Mackes-Carbon",
    "Mackes-Carbon-Light",
    "target",
    "__pycache__",
    ".goal-scratch",
}
SKIP_PATH_PARTS = (
    "/assets/fonts/",
    "/mde/assets/fonts/",
    "/assets/icons/",
    "/mde/assets/icons/",
    "/assets/themes/",
    "/branding/Mackes-Carbon/",
    "/frontend/dist/assets/",
    "/web/src/assets/fx-icons/",
    "/web/public/img/",
    "/web/public/assets/",
    "/.kombai/",
    "/node_modules/",
)
SKIP_DOC_NAMES = {
    "AGENTS.md",
    "CLAUDE.md",
    "requirements.txt",
    "requirements-backend-runtime.txt",
    "requirements-installer.txt",
    "requirements-search.txt",
}
DOC_EXTS = {".md", ".markdown", ".rst", ".pdf"}
TXT_OK = re.compile(
    r"(^|/)(docs|notes)/|(README|NOTICE|DISCLAIMER|LICENSE|CHANGELOG|CONTRIBUTING|SECURITY|SUPPORT|LEGAL)",
    re.I,
)
IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}
SKIP_IMG_PARTS = (
    "/icons/",
    "/icon/",
    "/fx-icons/",
    "/themes/",
    "/plymouth/neon-tech-penguin/box.png",
    "/plymouth/neon-tech-penguin/bullet.png",
    "/plymouth/neon-tech-penguin/entry.png",
    "/plymouth/neon-tech-penguin/lock.png",
    "/mod-art/",
    "/carbon/",
    "/kiron/",
    "/leanback/assets/",
    "icon-computer-",
    "icon-document-",
    "icon-folder-",
    "icon-go-",
    "icon-view-",
    "numbers.png",
    "hillshade.png",
)

PROJECTS = [
    {
        "slug": "map2",
        "title": "MAP2",
        "source": CACHE / "map2-audio",
        "github": "https://github.com/matthewmackes/map2-audio",
    },
    {
        "slug": "midi-matrix",
        "title": "Mackes MIDI Matrix",
        "source": CACHE / "mackes-midi-matrix",
        "github": "https://github.com/matthewmackes/mackes-midi-matrix",
    },
    {
        "slug": "construct",
        "title": "Construct",
        "source": CACHE / "magic-mesh",
        "github": "https://github.com/matthewmackes/magic-mesh",
    },
    {
        "slug": "browser-stack",
        "title": "Magic Mesh Browser Stack",
        "source": CACHE / "magic-mesh-browser-stack",
        "github": "https://github.com/matthewmackes/magic-mesh-browser-stack",
    },
    {
        "slug": "fedora-ws-setup",
        "title": "Fedora Workstation Setup",
        "source": Path("/home/mm/DEVELOPMENT-PROJECTS/fedora-ws-setup"),
        "github": "https://github.com/matthewmackes/fedora-ws-setup",
    },
    {
        "slug": "mackescode",
        "title": "MDE LLM-PROXY",
        "source": CACHE / "MACKESCODE-AI-PROXY",
        "github": "https://github.com/matthewmackes/MACKESCODE-AI-PROXY",
    },
    {
        "slug": "kdeconnect",
        "title": "MDE-KDECnt-Rust",
        "source": CACHE / "MDE-KDECnt-Rust",
        "github": "https://github.com/matthewmackes/MDE-KDECnt-Rust",
    },
]


def git_rev(path: Path) -> str:
    try:
        return subprocess.check_output(
            ["git", "-C", str(path), "rev-parse", "--short", "HEAD"],
            text=True,
        ).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "local"


def should_skip_dir(path: Path) -> bool:
    return any(part in SKIP_DIR_NAMES for part in path.parts)


def should_skip_path(rel: str) -> bool:
    padded = f"/{rel}/"
    return any(part in padded or part in f"/{rel}" for part in SKIP_PATH_PARTS)


def is_doc(rel: str) -> bool:
    path = Path(rel)
    if path.name in SKIP_DOC_NAMES:
        return False
    if should_skip_path(rel):
        return False
    ext = path.suffix.lower()
    if ext in DOC_EXTS:
        return True
    if ext == ".txt" and TXT_OK.search(rel):
        return True
    return False


def is_image(rel: str) -> bool:
    path = Path(rel)
    if path.suffix.lower() not in IMG_EXTS:
        return False
    if should_skip_path(rel):
        return False
    lowered = rel.lower()
    if any(part in lowered for part in SKIP_IMG_PARTS):
        return False
    # Keep product art, screenshots, diagrams, posters, evidence, brand marks.
    keep_roots = (
        "docs/",
        "evidence/",
        "branding/",
        "assets/brand/",
        "assets/wallpapers/",
        "assets/plymouth/",
        "web/public/posters/",
        "mde/assets/wallpapers/",
        "mde/assets/plymouth/",
        "mde/fidelity/evidence/",
        "frontend/public/brand/",
        "art/",
    )
    if any(rel.startswith(root) or f"/{root}" in f"/{rel}" for root in keep_roots):
        return True
    name = path.name.lower()
    if any(token in name for token in ("screenshot", "banner", "logo", "poster", "diagram")):
        return True
    if rel.count("/") == 0 and path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
        return True
    return False


def title_from_name(name: str) -> str:
    stem = Path(name).stem
    stem = stem.replace("_", " ").replace("-", " ")
    stem = re.sub(r"\s+", " ", stem).strip()
    return stem or name


def convert_image(src: Path, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix.lower() == ".svg":
        shutil.copy2(src, dest)
        return dest
    out = dest.with_suffix(".webp")
    with Image.open(src) as im:
        im = im.convert("RGBA") if im.mode in {"P", "LA"} else im
        if im.mode == "RGBA":
            background = Image.new("RGB", im.size, (22, 22, 22))
            background.paste(im, mask=im.split()[-1])
            im = background
        elif im.mode != "RGB":
            im = im.convert("RGB")
        im.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
        im.save(out, "WEBP", quality=80, method=4)
    return out


def render_markdown(text: str) -> str:
    body = markdown.markdown(
        text,
        extensions=["fenced_code", "tables", "sane_lists", "toc", "nl2br"],
        output_format="html5",
    )
    body = re.sub(r"<script\b[^>]*>.*?</script>", "", body, flags=re.I | re.S)
    return body


def write_html_doc(src: Path, dest: Path, title: str) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix.lower() == ".pdf":
        dest.write_text(
            f"<p class='doc-pdf'><a href='{html.escape(src.name)}'>Open {html.escape(title)}</a></p>"
            f"<iframe class='doc-frame' src='{html.escape(src.name)}' title='{html.escape(title)}'></iframe>",
            encoding="utf-8",
        )
        shutil.copy2(src, dest.with_suffix(".pdf"))
        return
    text = src.read_text(encoding="utf-8", errors="replace")
    if src.suffix.lower() in {".txt", ".rst"}:
        body = f"<pre>{html.escape(text)}</pre>"
    else:
        body = render_markdown(text)
    dest.write_text(body, encoding="utf-8")


def nest_insert(tree: dict, parts: list[str], leaf: dict) -> None:
    node = tree
    for part in parts[:-1]:
        node = node.setdefault(part, {})
    node[parts[-1]] = leaf


def tree_to_list(node: dict) -> list[dict]:
    items = []
    for name, value in sorted(node.items(), key=lambda kv: (not isinstance(kv[1], dict) or "href" in kv[1], kv[0].lower())):
        if isinstance(value, dict) and "href" not in value:
            items.append({"type": "folder", "name": name, "children": tree_to_list(value)})
        else:
            items.append(value)
    return items


def collect(source: Path) -> tuple[list[str], list[str]]:
    docs, images = [], []
    for dirpath, dirnames, filenames in os.walk(source):
        current = Path(dirpath)
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIR_NAMES and not d.startswith(".")]
        if should_skip_dir(current.relative_to(source) if current != source else Path(".")):
            dirnames[:] = []
            continue
        for name in filenames:
            path = current / name
            if name.startswith(".") or not path.is_file():
                continue
            rel = str(path.relative_to(source)).replace("\\", "/")
            if is_doc(rel):
                docs.append(rel)
            elif is_image(rel):
                images.append(rel)
    docs.sort()
    images.sort()
    return docs, images


def sync_project(project: dict) -> dict:
    source: Path = project["source"]
    slug = project["slug"]
    dest = OUT / slug
    if dest.exists():
        shutil.rmtree(dest)
    docs_dir = dest / "docs"
    gallery_dir = dest / "gallery"
    docs_dir.mkdir(parents=True)
    gallery_dir.mkdir(parents=True)

    docs, images = collect(source)
    doc_tree: dict = {}
    gallery_tree: dict = {}
    doc_items = []
    gallery_items = []

    for rel in docs:
        src = source / rel
        safe_rel = rel
        html_rel = str(Path(safe_rel).with_suffix(".html"))
        write_html_doc(src, docs_dir / html_rel, title_from_name(Path(rel).name))
        item = {
            "type": "doc",
            "name": Path(rel).name,
            "title": title_from_name(Path(rel).name),
            "path": rel,
            "href": f"repo/{slug}/docs/{html_rel}",
        }
        doc_items.append(item)
        nest_insert(doc_tree, rel.split("/"), item)

    for rel in images:
        src = source / rel
        out_rel = str(Path(rel).with_suffix(".webp" if src.suffix.lower() != ".svg" else ".svg"))
        try:
            written = convert_image(src, gallery_dir / out_rel)
        except Exception as exc:  # noqa: BLE001
            print(f"skip image {slug}:{rel}: {exc}")
            continue
        href = f"repo/{slug}/gallery/{written.relative_to(gallery_dir).as_posix()}"
        item = {
            "type": "image",
            "name": Path(rel).name,
            "title": title_from_name(Path(rel).name),
            "path": rel,
            "href": href,
        }
        gallery_items.append(item)
        nest_insert(gallery_tree, rel.split("/"), item)

    manifest = {
        "slug": slug,
        "title": project["title"],
        "github": project["github"],
        "revision": git_rev(source),
        "docs": doc_items,
        "gallery": gallery_items,
        "docTree": tree_to_list(doc_tree),
        "galleryTree": tree_to_list(gallery_tree),
    }
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"{slug}: {len(doc_items)} docs, {len(gallery_items)} images, rev {manifest['revision']}")
    return manifest


def write_local_project(slug: str, title: str, docs: dict[str, str], images: list[tuple[str, Path]]) -> None:
    dest = OUT / slug
    if dest.exists():
        shutil.rmtree(dest)
    docs_dir = dest / "docs"
    gallery_dir = dest / "gallery"
    docs_dir.mkdir(parents=True)
    gallery_dir.mkdir(parents=True)
    doc_tree: dict = {}
    gallery_tree: dict = {}
    doc_items = []
    gallery_items = []
    for rel, text in docs.items():
        html_rel = str(Path(rel).with_suffix(".html"))
        (docs_dir / rel).parent.mkdir(parents=True, exist_ok=True)
        (docs_dir / rel).write_text(text, encoding="utf-8")
        (docs_dir / html_rel).write_text(render_markdown(text), encoding="utf-8")
        item = {
            "type": "doc",
            "name": Path(rel).name,
            "title": title_from_name(Path(rel).name),
            "path": rel,
            "href": f"repo/{slug}/docs/{html_rel}",
        }
        doc_items.append(item)
        nest_insert(doc_tree, rel.split("/"), item)
    for rel, src in images:
        written = convert_image(src, gallery_dir / rel)
        href = f"repo/{slug}/gallery/{written.relative_to(gallery_dir).as_posix()}"
        item = {
            "type": "image",
            "name": Path(rel).name,
            "title": title_from_name(Path(rel).name),
            "path": rel,
            "href": href,
        }
        gallery_items.append(item)
        nest_insert(gallery_tree, rel.split("/"), item)
    manifest = {
        "slug": slug,
        "title": title,
        "github": "",
        "revision": "portal",
        "docs": doc_items,
        "gallery": gallery_items,
        "docTree": tree_to_list(doc_tree),
        "galleryTree": tree_to_list(gallery_tree),
    }
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"{slug}: {len(doc_items)} docs, {len(gallery_items)} images, rev portal")


def extract_public_docs(html_path: Path) -> dict[str, str]:
    text = html_path.read_text(encoding="utf-8")
    sections = re.findall(
        r'<section class="section"[^>]*>\s*<div class="section-head">.*?<h2>(.*?)</h2>.*?</div>(.*?)</section>',
        text,
        flags=re.S,
    )
    docs = {}
    lead = re.search(r'<p class="lead">(.*?)</p>', text, flags=re.S)
    overview = "# Overview\n\n"
    if lead:
        overview += re.sub("<[^>]+>", "", lead.group(1)).strip() + "\n"
    docs["overview.md"] = overview
    for heading, body in sections:
        name = re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-") + ".md"
        if name in {"gallery.md", "document-repository.md"}:
            continue
        plain = re.sub(r"<br\s*/?>", "\n", body)
        plain = re.sub(r"</p>", "\n\n", plain)
        plain = re.sub(r"</h3>", "\n\n", plain)
        plain = re.sub(r"</li>", "\n", plain)
        plain = re.sub(r"</tr>", "\n", plain)
        plain = re.sub(r"<[^>]+>", "", plain)
        plain = html.unescape(re.sub(r"\n{3,}", "\n\n", plain)).strip()
        docs[name] = f"# {html.unescape(heading)}\n\n{plain}\n"
    return docs


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for project in PROJECTS:
        if not project["source"].exists():
            raise SystemExit(f"missing source for {project['slug']}: {project['source']}")
        sync_project(project)

    write_local_project(
        "1994",
        "1994",
        extract_public_docs(ROOT / "1994.html"),
        [
            ("bios-window.png", ROOT / "art/1994/bios-window.png"),
            ("parameters-view.png", ROOT / "art/1994/parameters-view.png"),
            ("flow-view.png", ROOT / "art/1994/flow-view.png"),
            ("curves-view.png", ROOT / "art/1994/curves-view.png"),
            ("patches-view.png", ROOT / "art/1994/patches-view.png"),
            ("system-view.png", ROOT / "art/1994/system-view.png"),
            ("front-panel-view.png", ROOT / "art/1994/front-panel-view.png"),
        ],
    )
    write_local_project(
        "pedal",
        "1994 in a Pedal",
        extract_public_docs(ROOT / "pedal.html"),
        [
            ("screens/pedal-screen-play.png", ROOT / "art/pedal-screen-play.png"),
            ("screens/pedal-screen-eq.png", ROOT / "art/pedal-screen-eq.png"),
            ("screens/pedal-screen-levels.png", ROOT / "art/pedal-screen-levels.png"),
            ("screens/pedal-app-replica.png", ROOT / "art/pedal-app-replica.png"),
        ],
    )


if __name__ == "__main__":
    main()
