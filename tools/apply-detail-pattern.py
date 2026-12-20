#!/usr/bin/env python3
"""Apply the shared details-page tree, gallery, and document repository shell."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = {
    "1994.html": "1994",
    "pedal.html": "pedal",
    "map2.html": "map2",
    "midi-matrix.html": "midi-matrix",
    "mde-construct.html": "construct",
    "browser-stack.html": "browser-stack",
    "fedora-ws-setup.html": "fedora-ws-setup",
    "mackescode.html": "mackescode",
    "kdeconnect.html": "kdeconnect",
}

SHELL_START = """  <div class="detail-shell">
    <aside class="tree-panel" aria-label="Project tree">
      <div class="tree-panel-head">
        <p>Project tree</p>
      </div>
      <ul class="tree" id="project-tree" role="tree" aria-label="Overview, gallery and documents"></ul>
    </aside>
    <div class="detail-main">
      <div class="wrap" id="overview">
"""

SHELL_END = """      </div>
      <div class="wrap">
        <section class="section" id="gallery">
          <div class="section-head">
            <span class="icon icon-lg icon-image" aria-hidden="true"></span>
            <h2>Gallery</h2>
          </div>
          <p class="sub">Screenshots, diagrams and project artwork from this project's repository.</p>
          <p class="empty-note" id="gallery-empty" hidden>No screenshots are published for this project yet.</p>
          <div class="gallery-grid" id="gallery-grid"></div>
        </section>
        <section class="section" id="documents">
          <div class="section-head">
            <span class="icon icon-lg icon-folder" aria-hidden="true"></span>
            <h2>Document repository</h2>
          </div>
          <div class="doc-repo">
            <p class="doc-meta" id="doc-meta">Documents from this project.</p>
            <article class="doc-reader" id="doc-reader" aria-live="polite">
              <p class="empty-note">Choose a document in the tree to read it here.</p>
            </article>
          </div>
        </section>
      </div>
    </div>
  </div>
"""


def patch(path: Path, slug: str) -> None:
    text = path.read_text(encoding="utf-8")
    if 'class="detail-page"' in text:
        print(f"already patched {path.name}")
        return
    text = text.replace("<body>", f'<body class="detail-page" data-project="{slug}">', 1)
    marker = '  <div class="wrap">\n    <section class="section">'
    if marker not in text:
        raise SystemExit(f"content marker missing in {path.name}")
    text = text.replace(marker, SHELL_START + '    <section class="section">', 1)
    end = "  </div>\n</main>"
    if end not in text:
        raise SystemExit(f"end marker missing in {path.name}")
    text = text.replace(end, SHELL_END + "</main>", 1)
    text = text.replace("</body>", '  <script src="assets/js/detail.js"></script>\n</body>', 1)
    path.write_text(text, encoding="utf-8")
    print(f"patched {path.name}")


def main() -> None:
    for name, slug in PAGES.items():
        patch(ROOT / name, slug)


if __name__ == "__main__":
    main()
