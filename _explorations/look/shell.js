// Loads pages of the site, as it was before the redesign, in a frame and applies a design
// direction to them.
// The URL hash keeps the choice on reload, e.g. #1/people/pat-pataranutaporn/
(function () {
  "use strict";

  var LOOKS = [
    { name: "Before", note: "The site as it was before the redesign, for comparison." },
    { name: "Ink", css: "ink.css", logo: "/logo/svg/reverse/plain.svg", note: "A dark header and footer in the designer’s colours for dark backgrounds. The fans light up blue, and the paper’s edge is cut into scallops." },
    { name: "Cut paper", css: "paper.css", note: "Layers of paper with soft shadows. Blue fans show in the gap between the sheets, and portraits become printed photographs." },
    { name: "Mosaic", css: "mosaic.css", note: "A wall of Art Deco tiles fills the header, different in each section of the site. Every paper gets a tile of its own, and one tile in each wall is the cursor." },
    { name: "Big type", css: "type.css", note: "The words are the picture: heavy titles, a band of bold fans, blue numerals, and a serif for reading." },
    { name: "Inlay", css: "inlay.css", bodies: true, note: "Every mosaic pattern is set inside a fan, and every fan stands on a straight line. Each section has its own pattern, and one fan in each header is the cursor." }
  ];
  var PAGES = [
    ["Home", "/"],
    ["Research", "/research/"],
    ["People", "/people/"],
    ["Pat", "/people/pat-pataranutaporn/"],
    ["Andrew", "/people/andrew-head/"],
    ["Blog", "/blog/"]
  ];
  var HERE = "/_explorations/look/";
  var SITE = "/_explorations/before";

  var frame = document.getElementById("site");
  var note = document.getElementById("note");
  var BODIES = [["serif", "Serif"], ["sans", "Sans"]];
  var look = 5;
  var body = 0;
  var path = "/people/pat-pataranutaporn/";
  var scrollTo = 0;

  function buttons(parent, labels, onPick) {
    return labels.map(function (label, i) {
      var b = document.createElement("button");
      b.type = "button";
      b.textContent = label;
      b.addEventListener("click", function () { onPick(i); });
      document.getElementById(parent).appendChild(b);
      return b;
    });
  }
  var lookButtons = buttons("looks", LOOKS.map(function (l, i) { return i + " · " + l.name; }), pickLook);
  var bodyButtons = buttons("bodies", BODIES.map(function (b) { return b[1]; }), function (i) {
    body = i;
    pickLook(look);
  });
  var pageButtons = buttons("pages", PAGES.map(function (p) { return p[0]; }), function (i) { open(PAGES[i][1]); });

  function open(to) {
    frame.classList.remove("is-ready");
    frame.contentWindow.location.replace(SITE + to);
  }

  function pickLook(i) {
    look = (i + LOOKS.length) % LOOKS.length;
    scrollTo = frame.contentWindow.scrollY;
    frame.classList.remove("is-ready");
    frame.contentWindow.location.reload();
  }

  function onKey(e) {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === "ArrowRight") pickLook(look + 1);
    if (e.key === "ArrowLeft") pickLook(look - 1);
  }

  // Changes to the markup that every direction shares. They would be made in the HTML itself.
  function restructure(doc) {
    var head = doc.querySelector(".profile-head");
    if (!head) return;
    var portrait = head.querySelector(".profile-portrait");
    var figure = portrait.parentElement;
    if (figure === head) {
      figure = doc.createElement("div");
      portrait.replaceWith(figure);
      figure.append(portrait);
    }
    figure.className = "profile-figure";
    figure.nextElementSibling.className = "profile-id";
    // The bio moves up beside the portrait, so it no longer needs its own section and heading.
    var about = doc.getElementById("about-title").closest(".section");
    var bio = about.querySelector(".prose");
    bio.classList.add("profile-bio");
    head.append(bio);
    about.remove();
  }

  function addStyles(doc, file) {
    return new Promise(function (resolve) {
      var link = doc.createElement("link");
      link.rel = "stylesheet";
      link.href = HERE + file;
      link.onload = link.onerror = resolve;
      doc.head.append(link);
    });
  }

  frame.addEventListener("load", async function () {
    var doc = frame.contentDocument;
    var win = frame.contentWindow;
    if (!doc || win.location.href === "about:blank") return;
    path = win.location.pathname.replace(SITE, "");
    var chosen = LOOKS[look];

    if (chosen.css) {
      doc.documentElement.dataset.page = path.split("/")[1] || "home";
      doc.documentElement.dataset.body = BODIES[body][0];
      restructure(doc);
      if (chosen.logo) doc.querySelector(".brand img").src = chosen.logo;
      await Promise.all([addStyles(doc, "base.css"), addStyles(doc, chosen.css)]);
      await doc.fonts.ready;
    }

    lookButtons.forEach(function (b, i) { b.setAttribute("aria-pressed", String(i === look)); });
    pageButtons.forEach(function (b, i) { b.setAttribute("aria-pressed", String(PAGES[i][1] === path)); });
    var name = document.createElement("strong");
    name.textContent = look + " · " + chosen.name + " — ";
    note.replaceChildren(name, chosen.note + " (← → to switch)");
    document.getElementById("body-choice").hidden = !chosen.bodies;
    bodyButtons.forEach(function (b, i) { b.setAttribute("aria-pressed", String(i === body)); });
    history.replaceState(null, "", "#" + look + (chosen.bodies && body ? "-" + BODIES[body][0] : "") + path);

    // Other sites can't load inside the preview, so open them in a new tab.
    doc.querySelectorAll('a[href^="http"]').forEach(function (a) { a.target = "_blank"; a.rel = "noopener"; });

    doc.addEventListener("keydown", onKey);
    win.addEventListener("pagehide", function () { frame.classList.remove("is-ready"); });
    win.scrollTo({ top: scrollTo, behavior: "instant" });
    scrollTo = 0;
    frame.classList.add("is-ready");
  });
  document.addEventListener("keydown", onKey);

  var saved = /^#(\d)(-sans)?(\/.*)$/.exec(location.hash);
  if (saved && LOOKS[saved[1]]) {
    look = Number(saved[1]);
    body = saved[2] ? 1 : 0;
    path = saved[3];
  }
  frame.src = SITE + path;
})();
