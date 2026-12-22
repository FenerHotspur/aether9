/* AETHER9 site: dev log search and filters, gallery filters, accessible lightbox, mobile menu. No dependencies. */
(function () {
  "use strict";

  // ---- filters (dev log + media) -------------------------------------------------
  function setupFilter(listSel, itemSel, opts) {
    var list = document.querySelector(listSel);
    if (!list) return;
    var items = [].slice.call(list.querySelectorAll(itemSel));
    var chips = [].slice.call(document.querySelectorAll(".chips .chip"));
    var q = opts.search ? document.querySelector(opts.search) : null;
    var count = opts.count ? document.querySelector(opts.count) : null;
    var empty = opts.empty ? document.querySelector(opts.empty) : null;
    var cat = "";
    function apply() {
      var words = q ? q.value.toLowerCase().trim().split(/\s+/).filter(Boolean) : [];
      var shown = 0;
      items.forEach(function (it) {
        var okCat = !cat || it.getAttribute("data-cat") === cat;
        var text = it.getAttribute("data-text") || it.textContent.toLowerCase();
        var okQ = words.every(function (w) { return text.indexOf(w) >= 0; });
        it.hidden = !(okCat && okQ);
        if (!it.hidden) shown++;
      });
      if (count) count.textContent = shown + (shown === 1 ? " update" : " updates");
      if (empty) empty.hidden = shown > 0;
    }
    chips.forEach(function (c) {
      c.addEventListener("click", function () {
        cat = c.getAttribute("data-cat") || "";
        chips.forEach(function (x) { x.setAttribute("aria-pressed", String(x === c)); });
        apply();
      });
    });
    if (q) {
      q.addEventListener("input", apply);
      var m = location.search.match(/[?&]q=([^&]+)/);
      if (m) { q.value = decodeURIComponent(m[1].replace(/\+/g, " ")); apply(); }
    }
  }
  setupFilter(".log", ".log-item", { search: "#log-q", count: "#log-count", empty: "#log-empty" });
  setupFilter("#gallery", "li", {});
  setupFilter(".audit-rows", "tr", { search: "#log-q", empty: "#log-empty" });

  // ---- lightbox -----------------------------------------------------------------
  var links = [].slice.call(document.querySelectorAll("a[data-lightbox]"));
  if (links.length) {
    var box = document.createElement("div");
    box.className = "lb"; box.hidden = true;
    box.setAttribute("role", "dialog"); box.setAttribute("aria-modal", "true"); box.setAttribute("aria-label", "Image viewer");
    box.innerHTML = '<button type="button" class="lb-close" aria-label="Close">✕</button><button type="button" class="lb-prev" aria-label="Previous image">←</button>' +
      '<img alt=""><p class="lb-cap"></p><button type="button" class="lb-next" aria-label="Next image">→</button>';
    document.body.appendChild(box);
    var img = box.querySelector("img"), cap = box.querySelector(".lb-cap"), idx = 0, opener = null;
    function visible() { return links.filter(function (a) { return !a.closest("[hidden]"); }); }
    function show(i) {
      var v = visible(); if (!v.length) return;
      idx = (i + v.length) % v.length;
      var a = v[idx], im = a.querySelector("img");
      img.src = a.getAttribute("href"); img.alt = im ? im.alt : "";
      cap.innerHTML = "";
      cap.appendChild(document.createTextNode(a.getAttribute("data-caption") || ""));
      var m = document.createElement("span"); m.className = "mono"; m.textContent = (a.getAttribute("data-meta") || "") + "  ·  " + (idx + 1) + " / " + v.length;
      cap.appendChild(m);
    }
    function open(a) { opener = a; box.hidden = false; document.documentElement.classList.add("lb-open"); show(visible().indexOf(a)); box.querySelector(".lb-close").focus(); }
    function close() { box.hidden = true; document.documentElement.classList.remove("lb-open"); img.removeAttribute("src"); if (opener) opener.focus(); }
    links.forEach(function (a) { a.addEventListener("click", function (ev) { ev.preventDefault(); open(a); }); });
    box.querySelector(".lb-close").addEventListener("click", close);
    box.querySelector(".lb-prev").addEventListener("click", function () { show(idx - 1); });
    box.querySelector(".lb-next").addEventListener("click", function () { show(idx + 1); });
    box.addEventListener("click", function (ev) { if (ev.target === box) close(); });
    document.addEventListener("keydown", function (ev) {
      if (box.hidden) return;
      if (ev.key === "Escape") close();
      else if (ev.key === "ArrowLeft") show(idx - 1);
      else if (ev.key === "ArrowRight") show(idx + 1);
      else if (ev.key === "Tab") {
        var f = [].slice.call(box.querySelectorAll("button")), first = f[0], last = f[f.length - 1];
        if (ev.shiftKey && document.activeElement === first) { ev.preventDefault(); last.focus(); }
        else if (!ev.shiftKey && document.activeElement === last) { ev.preventDefault(); first.focus(); }
      }
    });
  }

  // ---- mobile menu: close on Escape / outside click ---------------------------------
  var menu = document.querySelector(".menu");
  if (menu) {
    document.addEventListener("click", function (ev) { if (menu.open && !menu.contains(ev.target)) menu.open = false; });
    document.addEventListener("keydown", function (ev) { if (ev.key === "Escape" && menu.open) { menu.open = false; menu.querySelector("summary").focus(); } });
  }
})();
