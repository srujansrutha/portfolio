(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var fine = window.matchMedia("(pointer: fine)").matches;

  /* ---------- reading progress, solid nav, active link ---------- */
  var bar = $(".progress"), nav = $(".nav"), rail = $("#timeline"), ticking = false;
  var spy = $$(".links a[href^='#']").filter(function (a) { return a.getAttribute("href").length > 1; })
    .map(function (a) { return { a: a, s: $(a.getAttribute("href")) }; }).filter(function (x) { return x.s; });
  function onScroll() {
    ticking = false;
    var h = document.documentElement, max = h.scrollHeight - h.clientHeight, y = window.scrollY;
    bar.style.transform = "scaleX(" + (max > 0 ? y / max : 0) + ")";
    nav.classList.toggle("solid", y > 24);
    var mid = y + window.innerHeight * 0.35, cur = null;
    spy.forEach(function (x) { if (x.s.offsetTop <= mid) cur = x; });
    spy.forEach(function (x) { x.a.classList.toggle("on", x === cur); });
    if (rail) {
      var r = rail.getBoundingClientRect(), p = (window.innerHeight * 0.6 - r.top) / r.height;
      rail.style.setProperty("--p", Math.max(0, Math.min(1, p)).toFixed(3));
    }
  }
  window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  window.addEventListener("resize", onScroll);
  onScroll();

  /* ---------- reveal on scroll + count-up ---------- */
  function countUp(el) {
    var end = parseFloat(el.getAttribute("data-count")), dec = parseInt(el.getAttribute("data-dec") || "0", 10),
        suf = el.getAttribute("data-suffix") || "";
    if (!(end >= 10 || dec)) return;
    var t0 = null, dur = 1300;
    function step(t) {
      if (t0 === null) t0 = t;
      var k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3);
      el.textContent = (end * e).toFixed(dec) + suf;
      if (k < 1) requestAnimationFrame(step);
    }
    el.textContent = (0).toFixed(dec) + suf; requestAnimationFrame(step);
  }
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        e.target.classList.add("in"); $$("[data-count]", e.target).forEach(countUp);
        if (e.target.hasAttribute("data-count")) countUp(e.target);
        io.unobserve(e.target);
      });
    }, { threshold: 0.18 });
    $$(".rv, .edu article").forEach(function (el) { io.observe(el); });
    $$(".facts b").forEach(function (el) { io.observe(el); });
  } else { $$(".rv").forEach(function (el) { el.classList.add("in"); }); $$(".edu article").forEach(function (el) { el.classList.add("in"); }); }

  /* ---------- hero: the avatar's eyes follow the pointer ---------- */
  var eyes = [$("#eyeL"), $("#eyeR")], frame = $("#frame");
  if (frame && fine) {
    document.addEventListener("pointermove", function (e) {
      var r = frame.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height * 0.55;
      var dx = e.clientX - cx, dy = e.clientY - cy, d = Math.hypot(dx, dy) || 1, m = Math.min(4, d / 60);
      eyes.forEach(function (el) { el.style.transform = "translate(" + (dx / d * m).toFixed(2) + "px," + (dy / d * m).toFixed(2) + "px)"; });
    }, { passive: true });
  }

  /* ---------- magnetic buttons ---------- */
  if (fine) {
    $$("[data-magnet]").forEach(function (b) {
      b.addEventListener("pointermove", function (e) {
        var r = b.getBoundingClientRect();
        b.style.transform = "translate(" + ((e.clientX - r.left - r.width / 2) * 0.18).toFixed(1) + "px," + ((e.clientY - r.top - r.height / 2) * 0.28).toFixed(1) + "px)";
      });
      b.addEventListener("pointerleave", function () { b.style.transform = ""; });
    });
  }

  /* ---------- scrollytelling: the active step lights its panel ---------- */
  var tiles = $("#tiles");
  if (tiles) {
    var lit = {}; for (var k = 0; k < 14; k++) lit[(k * 37 + 11) % 96] = k;
    for (var i = 0; i < 96; i++) { var b = document.createElement("b"); if (i in lit) { b.className = "l"; b.style.setProperty("--i", lit[i]); } tiles.appendChild(b); }
  }
  /* Evaluate panel: 50 test samples tick through, 49 pass, so the ring lands on 98% */
  var dots = $("#evdots"), ringTxt = $(".ring text:not(.s)"), tally = $("#tally"), evalRaf = 0;
  if (dots) for (var d = 0; d < 50; d++) { var di = document.createElement("i"); di.style.setProperty("--i", d); if (d === 31) di.className = "x"; dots.appendChild(di); }
  function runEval(on) {
    cancelAnimationFrame(evalRaf);
    if (!ringTxt || !tally) return;
    if (!on) { ringTxt.textContent = "98%"; tally.textContent = "49"; return; }
    var t0 = performance.now();
    function tick(now) {
      var k = Math.min(1, (now - t0) / 3100);

      ringTxt.textContent = Math.round(98 * Math.min(1, (now - t0) / 1800)) + "%";
      tally.textContent = Math.max(0, Math.min(49, Math.round(49 * (now - t0 - 600) / 2500)));
      if (k < 1) evalRaf = requestAnimationFrame(tick); else { ringTxt.textContent = "98%"; tally.textContent = "49"; }
    }
    evalRaf = requestAnimationFrame(tick);
  }
  var steps = $$(".step"), panels = $$(".panel"), cur = -1;
  function show(n) {
    steps.forEach(function (s, i) { s.classList.toggle("on", i === n); });
    panels.forEach(function (p, i) { p.classList.toggle("on", i === n); });
    if (n !== cur) { if (n === 2) runEval(true); else if (cur === 2) runEval(false); cur = n; }
  }
  if (steps.length) {
    show(0);
    if ("IntersectionObserver" in window) {
      var so = new IntersectionObserver(function (es) {
        es.forEach(function (e) { if (e.isIntersecting) show(steps.indexOf(e.target)); });
      }, { rootMargin: "-42% 0px -42% 0px" });
      steps.forEach(function (s) { so.observe(s); });
    }
  }

  /* ---------- projects: one open at a time ---------- */
  $$(".proj > button").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var item = btn.parentNode, open = !item.classList.contains("open");
      $$(".proj.open").forEach(function (o) { o.classList.remove("open"); $("button", o).setAttribute("aria-expanded", "false"); });
      if (open) { item.classList.add("open"); btn.setAttribute("aria-expanded", "true"); }
    });
  });
  var first = $(".proj > button"); if (first && !calm) { /* leave all closed: the list is short enough to scan */ }

  /* ---------- toolkit tabs ---------- */
  var kit = $("#kit"), groups = [];
  try { groups = JSON.parse($("#kit-data").textContent); } catch (e) {}
  var tabs = $$("#tabs button");
  function showGroup(n) {
    tabs.forEach(function (t, i) { t.setAttribute("aria-selected", i === n ? "true" : "false"); t.tabIndex = i === n ? 0 : -1; });
    kit.innerHTML = "";
    (groups[n] ? groups[n].items : []).forEach(function (name, i) {
      var s = document.createElement("span"); s.textContent = name; s.style.setProperty("--i", i); kit.appendChild(s);
    });
  }
  tabs.forEach(function (t, i) {
    t.addEventListener("click", function () { showGroup(i); });
    t.addEventListener("keydown", function (e) {
      var d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0; if (!d) return;
      var n = (i + d + tabs.length) % tabs.length; showGroup(n); tabs[n].focus(); e.preventDefault();
    });
  });
  if (tabs.length) showGroup(0);

  /* ---------- copy the email ---------- */
  var mail = $("#mail"), note = $("#copied");
  if (mail) mail.addEventListener("click", function () {
    var v = mail.getAttribute("data-email");
    function done(ok) { note.textContent = ok ? "Copied to clipboard" : "Press Ctrl+C to copy"; setTimeout(function () { note.textContent = "Click to copy"; }, 2200); }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(v).then(function () { done(true); }, function () { done(false); });
    else { var r = document.createRange(); r.selectNodeContents(mail); var s = window.getSelection(); s.removeAllRanges(); s.addRange(r); done(false); }
  });
  /* ---------- COMMS chat (server /api/chat) ---------- */
  var chat = $("#chat"), msgs = $("#msgs"), input = $("#chatin"), form = $("#chatform"), busy = false, opener = null;
  function openChat(from) {
    opener = from || null; chat.classList.add("open"); chat.setAttribute("aria-hidden", "false");
    setTimeout(function () { input.focus(); }, 60);
  }
  function closeChat() {
    chat.classList.remove("open"); chat.setAttribute("aria-hidden", "true");
    if (opener && opener.focus) opener.focus();
  }
  function bubble(text, cls) {
    var b = document.createElement("div"); b.className = "m " + (cls || ""); b.textContent = text;
    msgs.appendChild(b); msgs.scrollTop = msgs.scrollHeight; return b;
  }
  function ask(text) {
    text = (text || "").trim(); if (!text || busy) return; busy = true;
    bubble(text, "u");
    var wait = bubble(".", "dots"), n = 0, iv = setInterval(function () { n = (n + 1) % 4; wait.textContent = new Array(n + 2).join("."); }, 350);
    fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ message: text }) })
      .then(function (r) { if (!r.ok) throw new Error("bad"); return r.json(); })
      .then(function (d) { wait.className = "m"; wait.textContent = d.response || "I could not find an answer to that."; })
      .catch(function () { wait.className = "m"; wait.textContent = "I could not reach the server. You can write to Srujan directly at srujansrutha01@gmail.com."; })
      .then(function () { clearInterval(iv); msgs.scrollTop = msgs.scrollHeight; busy = false; });
  }
  $$("[data-open-chat]").forEach(function (b) { b.addEventListener("click", function (e) { e.preventDefault(); openChat(b); }); });
  $("[data-close-chat]").addEventListener("click", closeChat);
  form.addEventListener("submit", function (e) { e.preventDefault(); var v = input.value; input.value = ""; ask(v); });
  $$("[data-suggest]").forEach(function (b) { b.addEventListener("click", function () { ask(b.getAttribute("data-suggest")); }); });
  document.addEventListener("keydown", function (e) {
    var tag = (document.activeElement && document.activeElement.tagName) || "";
    if (e.key === "Escape" && chat.classList.contains("open")) closeChat();
    if (e.key === "/" && !/INPUT|TEXTAREA/.test(tag) && !e.ctrlKey && !e.metaKey) { e.preventDefault(); openChat(null); }
  });

  /* ---------- contact form (server /api/contact) ---------- */
  var cf = $("[data-contact-form]");
  if (cf) cf.addEventListener("submit", function (e) {
    e.preventDefault();
    var st = $("[data-cf-status]"), btn = $("button", cf);
    st.textContent = "Sending..."; btn.disabled = true;
    fetch("/api/contact", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: $("[data-cf=name]", cf).value, email: $("[data-cf=email]", cf).value, message: $("[data-cf=message]", cf).value }) })
      .then(function (r) { if (!r.ok) throw new Error("bad"); return r.json(); })
      .then(function (d) { st.textContent = d.message || "Message sent."; cf.reset(); })
      .catch(function () { st.textContent = "That did not go through. Please email srujansrutha01@gmail.com instead."; })
      .then(function () { btn.disabled = false; });
  });
})();
