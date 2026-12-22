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

  // ---- Earth Return: flight profile scrubber --------------------------------------
  var dataEl = document.getElementById("profile-data"), scrub = document.getElementById("scrub");
  if (dataEl && scrub) {
    var rows = JSON.parse(dataEl.textContent), svg = document.getElementById("profile"), cur = document.getElementById("cursor");
    var L = +svg.getAttribute("data-l"), R = +svg.getAttribute("data-r"), W = svg.viewBox.baseVal.width;
    var peakI = 0; rows.forEach(function (r, i) { if (r[4] > rows[peakI][4]) peakI = i; });
    var put = function (id, t) { document.getElementById(id).textContent = t; };
    var stage = function (r, i) {
      var a = r[1], t = r[0];
      if (i === rows.length - 1) return "Splashdown";
      if (a > 2200) return "Earth approach";
      if (a > 500) return "Service module separation";
      if (r[4] < 8 && i < peakI) return "Atmospheric interface";
      if (r[4] < 100 && i < peakI) return "Plasma formation";
      if (r[4] >= 60 && i <= peakI + 60 && a > 40) return "Peak heating";
      if (a > 7.3) return "Deceleration";
      if (a > 3.26) return "Drogue deployment";
      if (a > 2.84) return "Main parachute reefing";
      if (a > 0.45) return "Full parachute deployment";
      return "Ocean approach";
    };
    var upd = function () {
      var i = +scrub.value, r = rows[i], x = L + (W - L - R) * i / (rows.length - 1), t = r[0], s = stage(r, i);
      cur.setAttribute("d", "M" + x.toFixed(1) + " 20V" + (svg.viewBox.baseVal.height - 40));
      put("r-t", Math.abs(t) >= 600 ? (t / 60).toFixed(1) + " min" : t + " s");
      put("r-a", r[1] >= 10 ? Math.round(r[1]).toLocaleString("en") + " km" : Math.round(r[1] * 1000).toLocaleString("en") + " m");
      put("r-v", r[2] >= 1000 ? (r[2] / 1000).toFixed(1) + " km/s" : r[2] + " m/s");
      put("r-g", r[3].toFixed(1) + " g"); put("r-q", Math.round(r[4]) + " W/cm\u00b2"); put("r-s", s);
      scrub.setAttribute("aria-valuetext", s + ", " + document.getElementById("r-a").textContent);
    };
    scrub.addEventListener("input", upd);
    svg.addEventListener("pointerdown", function (ev) {
      var b = svg.getBoundingClientRect(), f = ((ev.clientX - b.left) / b.width * W - L) / (W - L - R);
      scrub.value = Math.round(Math.max(0, Math.min(1, f)) * (rows.length - 1)); upd();
    });
    upd();
  }

  // ---- Earth Return: highlight the stage in view -----------------------------------
  var rail = [].slice.call(document.querySelectorAll(".rail a"));
  if (rail.length && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (x) {
        if (!x.isIntersecting) return;
        rail.forEach(function (a) { if (a.getAttribute("data-stage") === x.target.id) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
      });
    }, { rootMargin: "-30% 0px -60% 0px" });
    [].forEach.call(document.querySelectorAll(".stage"), function (s) { io.observe(s); });
  }

  // ---- Spacecraft diagram ----------------------------------------------------------
  var parts = [].slice.call(document.querySelectorAll(".part")), hots = [].slice.call(document.querySelectorAll(".hot"));
  if (parts.length) {
    var pick = function (id, scroll) {
      parts.forEach(function (b) { var on = b.getAttribute("data-part") === id; b.setAttribute("aria-pressed", String(on)); if (on && scroll) b.scrollIntoView({ block: "nearest" }); });
      hots.forEach(function (h) { h.classList.toggle("on", h.getAttribute("data-part") === id); });
    };
    parts.forEach(function (b) { b.addEventListener("click", function () { pick(b.getAttribute("data-part")); }); b.addEventListener("mouseenter", function () { pick(b.getAttribute("data-part")); }); });
    hots.forEach(function (h) { h.addEventListener("click", function () { pick(h.getAttribute("data-part"), true); }); });
    pick("shield");
  }
})();
