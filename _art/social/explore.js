// Puts the chosen banner and profile picture into every mock-up.
// The URL hash keeps the choice on reload, e.g. #peacock-logo-dark
(function () {
  "use strict";

  var OPTIONS = {
    banner: ["header", "wall", "peacock", "paper", "skyline"],
    picture: ["logo", "fans", "closeup", "medallion"],
    theme: ["light", "dark"]
  };
  var KINDS = Object.keys(OPTIONS);
  var choice = {};
  var saved = location.hash.slice(1).split("-");
  KINDS.forEach(function (kind, i) {
    choice[kind] = OPTIONS[kind].indexOf(saved[i]) < 0 ? OPTIONS[kind][0] : saved[i];
  });

  function show() {
    document.querySelectorAll("[data-shape]").forEach(function (img) {
      img.src = "art/" + choice.banner + "-" + img.dataset.shape + ".svg";
    });
    document.querySelectorAll("[data-face]").forEach(function (img) {
      img.src = "art/picture-" + choice.picture + ".svg";
    });
    KINDS.forEach(function (kind) {
      document.querySelectorAll("button[data-" + kind + "]").forEach(function (b) {
        b.setAttribute("aria-pressed", String(b.dataset[kind] === choice[kind]));
      });
    });
    document.body.classList.toggle("is-dark", choice.theme === "dark");
    history.replaceState(null, "", "#" + KINDS.map(function (kind) { return choice[kind]; }).join("-"));
  }

  document.addEventListener("click", function (e) {
    var button = e.target.closest("button");
    if (!button) return;
    KINDS.forEach(function (kind) {
      if (button.dataset[kind]) choice[kind] = button.dataset[kind];
    });
    show();
  });

  document.addEventListener("keydown", function (e) {
    var step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (!step || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
    var all = OPTIONS.banner;
    choice.banner = all[(all.indexOf(choice.banner) + step + all.length) % all.length];
    show();
  });

  show();
})();
