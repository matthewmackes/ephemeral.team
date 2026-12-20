(() => {
  const page = document.body;
  if (!page.classList.contains("detail-page")) return;

  const project = page.dataset.project;
  const treeRoot = document.getElementById("project-tree");
  const galleryRoot = document.getElementById("gallery-grid");
  const galleryEmpty = document.getElementById("gallery-empty");
  const docReader = document.getElementById("doc-reader");
  const docMeta = document.getElementById("doc-meta");
  const overview = document.getElementById("overview");

  const state = {
    manifest: null,
    selected: null,
    nodes: [],
  };

  function el(tag, attrs = {}, children = []) {
    const node = document.createElement(tag);
    Object.entries(attrs).forEach(([key, value]) => {
      if (key === "className") node.className = value;
      else if (key === "text") node.textContent = value;
      else if (key.startsWith("on") && typeof value === "function") node.addEventListener(key.slice(2), value);
      else if (value !== undefined && value !== null) node.setAttribute(key, value);
    });
    children.forEach((child) => node.append(child));
    return node;
  }

  function icon(name) {
    return el("span", { className: `icon tree-icon icon-${name}`, "aria-hidden": "true" });
  }

  function caret(expanded, leaf) {
    const mark = el("span", {
      className: `icon tree-caret ${leaf ? "is-leaf" : expanded ? "icon-chevron-down" : "icon-chevron"}`,
      "aria-hidden": "true",
    });
    return mark;
  }

  function sectionId(text) {
    return text.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  }

  function overviewItems() {
    const items = [{ type: "section", name: "Overview", href: "#overview", icon: "catalog" }];
    document.querySelectorAll("#overview .section-head h2").forEach((heading) => {
      const section = heading.closest("section");
      if (!section.id) section.id = sectionId(heading.textContent);
      items.push({
        type: "section",
        name: heading.textContent.trim(),
        href: `#${section.id}`,
        icon: "document",
      });
    });
    items.push({ type: "section", name: "Gallery", href: "#gallery", icon: "image" });
    items.push({ type: "section", name: "Document repository", href: "#documents", icon: "folder" });
    return items;
  }

  function makeLeaf(item, depth, kind) {
    const li = el("li", { role: "none" });
    const row = el("button", {
      className: "tree-row",
      type: "button",
      role: "treeitem",
      "aria-selected": "false",
      "data-kind": kind,
      "data-href": item.href || "",
      title: item.title || item.name,
    });
    row.style.setProperty("--depth", String(depth));
    row.append(caret(false, true), icon(item.icon || (kind === "image" ? "image" : "document")));
    row.append(el("span", { className: "tree-label", text: item.title || item.name }));
    li.append(row);
    return li;
  }

  function makeBranch(name, children, depth, iconName) {
    const li = el("li", { role: "none", className: depth < 2 ? "is-open" : "" });
    const row = el("button", {
      className: "tree-row",
      type: "button",
      role: "treeitem",
      "aria-expanded": depth < 2 ? "true" : "false",
      "aria-selected": "false",
      "data-kind": "branch",
      title: name,
    });
    row.style.setProperty("--depth", String(depth));
    row.append(caret(depth < 2, false), icon(iconName));
    row.append(el("span", { className: "tree-label", text: name }));
    const list = el("ul", { role: "group" });
    children.forEach((child) => list.append(child));
    li.append(row, list);
    return li;
  }

  function renderTreeNodes(nodes, depth, kind) {
    return nodes.map((node) => {
      if (node.type === "folder") {
        const kids = renderTreeNodes(node.children || [], depth + 1, kind);
        return makeBranch(node.name, kids, depth, "folder");
      }
      return makeLeaf(node, depth, kind);
    });
  }

  function buildTree(manifest) {
    treeRoot.replaceChildren();
    const overviewBranch = makeBranch(
      "Overview",
      overviewItems().map((item) => makeLeaf(item, 2, "section")),
      0,
      "catalog",
    );
    const galleryChildren = manifest.galleryTree.length
      ? renderTreeNodes(manifest.galleryTree, 1, "image")
      : [makeLeaf({ name: "No screenshots published", href: "#gallery", icon: "image" }, 1, "section")];
    const galleryBranch = makeBranch("Gallery", galleryChildren, 0, "image");
    const docChildren = manifest.docTree.length
      ? renderTreeNodes(manifest.docTree, 1, "doc")
      : [makeLeaf({ name: "No documents published", href: "#documents", icon: "document" }, 1, "section")];
    const docBranch = makeBranch("Document repository", docChildren, 0, "folder");
    treeRoot.append(overviewBranch, galleryBranch, docBranch);
    state.nodes = [...treeRoot.querySelectorAll('[role="treeitem"]')];
    state.nodes.forEach((node, index) => {
      node.tabIndex = index === 0 ? 0 : -1;
    });
  }

  function visibleNodes() {
    return state.nodes.filter((node) => {
      let parent = node.parentElement;
      while (parent && parent !== treeRoot) {
        if (parent.matches("li") && parent.querySelector(":scope > ul") && !parent.classList.contains("is-open")) {
          if (parent.querySelector(":scope > [role='treeitem']") !== node) return false;
        }
        parent = parent.parentElement;
      }
      return node.offsetParent !== null || node === document.activeElement;
    });
  }

  function selectNode(node, activate) {
    state.nodes.forEach((item) => {
      item.setAttribute("aria-selected", item === node ? "true" : "false");
      item.tabIndex = item === node ? 0 : -1;
    });
    state.selected = node;
    node.focus();
    if (activate) activateNode(node);
  }

  function setBranch(node, open) {
    const item = node.closest("li");
    if (!item || !item.querySelector(":scope > ul")) return;
    item.classList.toggle("is-open", open);
    node.setAttribute("aria-expanded", open ? "true" : "false");
    const mark = node.querySelector(".tree-caret");
    mark.classList.toggle("icon-chevron-down", open);
    mark.classList.toggle("icon-chevron", !open);
  }

  async function openDoc(href, title) {
    overview.hidden = true;
    document.getElementById("gallery").hidden = true;
    document.getElementById("documents").hidden = false;
    docMeta.textContent = title;
    docReader.innerHTML = "<p class='empty-note'>Loading document…</p>";
    try {
      const response = await fetch(href);
      if (!response.ok) throw new Error(response.statusText);
      docReader.innerHTML = await response.text();
    } catch (error) {
      docReader.innerHTML = `<p class="empty-note">This document could not be loaded.</p>`;
    }
    document.getElementById("documents").scrollIntoView({ block: "start" });
  }

  function showOverview(hash) {
    overview.hidden = false;
    document.getElementById("gallery").hidden = false;
    document.getElementById("documents").hidden = false;
    const target = hash ? document.querySelector(hash) : overview;
    if (target) target.scrollIntoView({ block: "start" });
  }

  function focusGallery(href) {
    showOverview("#gallery");
    galleryRoot.querySelectorAll(".gallery-card").forEach((card) => {
      const active = card.dataset.href === href;
      card.classList.toggle("is-active", active);
      if (active) card.scrollIntoView({ block: "center" });
    });
  }

  function activateNode(node) {
    const kind = node.dataset.kind;
    if (kind === "branch") {
      const open = node.getAttribute("aria-expanded") === "true";
      setBranch(node, !open);
      return;
    }
    if (kind === "doc") {
      openDoc(node.dataset.href, node.getAttribute("title") || node.textContent.trim());
      history.replaceState(null, "", `#doc=${encodeURIComponent(node.dataset.href)}`);
      return;
    }
    if (kind === "image") {
      focusGallery(node.dataset.href);
      history.replaceState(null, "", `#image=${encodeURIComponent(node.dataset.href)}`);
      return;
    }
    showOverview(node.dataset.href);
    history.replaceState(null, "", node.dataset.href || "#overview");
  }

  function renderGallery(manifest) {
    galleryRoot.replaceChildren();
    if (!manifest.gallery.length) {
      galleryEmpty.hidden = false;
      return;
    }
    galleryEmpty.hidden = true;
    manifest.gallery.forEach((item) => {
      const figure = el("figure", { className: "gallery-card", "data-href": item.href });
      const img = el("img", { src: item.href, alt: item.title, loading: "lazy" });
      figure.append(img, el("figcaption", { text: item.title }));
      figure.addEventListener("click", () => focusGallery(item.href));
      galleryRoot.append(figure);
    });
  }

  treeRoot.addEventListener("click", (event) => {
    const row = event.target.closest('[role="treeitem"]');
    if (!row) return;
    const caretHit = event.target.closest(".tree-caret");
    if (row.dataset.kind === "branch" && caretHit) {
      const open = row.getAttribute("aria-expanded") === "true";
      setBranch(row, !open);
      selectNode(row, false);
      return;
    }
    selectNode(row, true);
  });

  treeRoot.addEventListener("keydown", (event) => {
    const current = event.target.closest('[role="treeitem"]');
    if (!current) return;
    const nodes = visibleNodes();
    const index = nodes.indexOf(current);
    if (event.key === "ArrowDown") {
      event.preventDefault();
      if (nodes[index + 1]) selectNode(nodes[index + 1], false);
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      if (nodes[index - 1]) selectNode(nodes[index - 1], false);
    } else if (event.key === "ArrowRight") {
      event.preventDefault();
      if (current.dataset.kind === "branch" && current.getAttribute("aria-expanded") !== "true") {
        setBranch(current, true);
      } else if (current.dataset.kind === "branch") {
        const first = current.closest("li").querySelector(":scope > ul [role='treeitem']");
        if (first) selectNode(first, false);
      }
    } else if (event.key === "ArrowLeft") {
      event.preventDefault();
      if (current.dataset.kind === "branch" && current.getAttribute("aria-expanded") === "true") {
        setBranch(current, false);
      } else {
        const parent = current.closest("ul")?.closest("li")?.querySelector(":scope > [role='treeitem']");
        if (parent) selectNode(parent, false);
      }
    } else if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      activateNode(current);
    } else if (event.key === "Home") {
      event.preventDefault();
      if (nodes[0]) selectNode(nodes[0], false);
    } else if (event.key === "End") {
      event.preventDefault();
      if (nodes.length) selectNode(nodes[nodes.length - 1], false);
    }
  });

  fetch(`repo/${project}/manifest.json`)
    .then((response) => {
      if (!response.ok) throw new Error("manifest missing");
      return response.json();
    })
    .then((manifest) => {
      state.manifest = manifest;
      buildTree(manifest);
      renderGallery(manifest);
      const source = manifest.github
        ? `${manifest.docs.length} documents and ${manifest.gallery.length} images from ${manifest.github} at ${manifest.revision}.`
        : `${manifest.docs.length} public documents and ${manifest.gallery.length} images from this portal.`;
      docMeta.textContent = source;
      docReader.innerHTML = "<p class='empty-note'>Choose a document in the tree to read it here.</p>";
      const hash = decodeURIComponent(location.hash || "");
      if (hash.startsWith("#doc=")) {
        const href = hash.slice(5);
        const node = state.nodes.find((item) => item.dataset.href === href);
        if (node) selectNode(node, true);
      } else if (hash.startsWith("#image=")) {
        focusGallery(hash.slice(7));
      }
    })
    .catch(() => {
      treeRoot.innerHTML = "<li class='empty-note'>The project tree could not be loaded.</li>";
      galleryEmpty.hidden = false;
    });
})();
