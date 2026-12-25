(function () {
  "use strict";

  var latest = document.getElementById("latest-posts");

  async function loadPosts() {
    var response = await fetch("/blog/", { mode: "same-origin" });
    if (!response.ok) throw new Error("Blog returned HTTP " + response.status);

    var blog = new DOMParser().parseFromString(await response.text(), "text/html");
    var list = blog.getElementById("blog-posts");
    if (!list) throw new Error("Missing #blog-posts on the blog page");

    var posts = Array.from(list.querySelectorAll(":scope > .entry:not(.is-open)")).slice(0, 3);
    if (!posts.length) return;

    list.replaceChildren(...posts);
    // Relative links and fragment links still belong to the blog, not the homepage.
    list.querySelectorAll("a[href]").forEach(function (link) {
      var url = new URL(link.getAttribute("href"), response.url);
      if (url.origin === location.origin) link.href = url.pathname + url.search + url.hash;
    });
    latest.replaceChildren(list);
  }

  loadPosts().catch(function (error) {
    console.error("Could not load the latest blog posts:", error);
    latest.querySelector("p").textContent = "The latest posts could not be loaded.";
  });
})();
