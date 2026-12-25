// Variant switcher for the People page explorations. Arrow keys cycle variants.
// The URL hash (#2, or #2-full with sample people) keeps the choice on reload.
(function () {
  "use strict";

  var variants = Array.from(document.querySelectorAll(".variant"));
  var bar = document.querySelector(".switcher-buttons");
  var desc = document.getElementById("variant-desc");
  var full = document.getElementById("full-lab");
  var current = 0;

  var buttons = variants.map(function (v, i) {
    var b = document.createElement("button");
    b.type = "button";
    b.textContent = i + " · " + v.dataset.name;
    b.addEventListener("click", function () { show(i); });
    bar.appendChild(b);
    return b;
  });

  function show(i) {
    current = (i + variants.length) % variants.length;
    variants.forEach(function (v, j) { v.hidden = j !== current; });
    buttons.forEach(function (b, j) { b.setAttribute("aria-pressed", String(j === current)); });
    document.querySelectorAll("[data-when]").forEach(function (el) {
      el.hidden = el.dataset.when !== (full.checked ? "full" : "now");
    });

    var name = document.createElement("strong");
    name.textContent = current + " · " + variants[current].dataset.name + " — ";
    desc.replaceChildren(name, variants[current].dataset.note + " (← → to switch)");
    history.replaceState(null, "", "#" + current + (full.checked ? "-full" : ""));
  }

  full.addEventListener("change", function () { show(current); });

  document.addEventListener("keydown", function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === "ArrowRight") show(current + 1);
    if (e.key === "ArrowLeft") show(current - 1);
  });

  var saved = /^#(\d+)(-full)?$/.exec(location.hash);
  full.checked = Boolean(saved && saved[2]);
  show(saved ? Number(saved[1]) : 1);
})();
