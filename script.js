
(() => {
  "use strict";

  // Metricool website analytics (shared by every page loading /script.js).
  // Load the tracker once and initialise the RHP tracking hash after it is ready.
  if (!window.__rhpMetricoolLoaded) {
    window.__rhpMetricoolLoaded = true;
    const trackerScript = document.createElement("script");
    trackerScript.type = "text/javascript";
    trackerScript.async = true;
    trackerScript.src = "https://tracker.metricool.com/resources/be.js";
    trackerScript.onload = () => {
      if (window.beTracker && typeof window.beTracker.t === "function") {
        window.beTracker.t({
          hash: "d2256882b2be0993a03a3c11b42e20f1"
        });
      }
    };
    document.head.appendChild(trackerScript);
  }

  // Mobile navigation
  const menuButton = document.querySelector(".menu-toggle");
  const nav = document.querySelector("#primary-nav");

  if (menuButton && nav) {
    menuButton.addEventListener("click", () => {
      const expanded =
        menuButton.getAttribute("aria-expanded") === "true";

      menuButton.setAttribute("aria-expanded", String(!expanded));
      nav.classList.toggle("open", !expanded);
    });

    nav.querySelectorAll("a").forEach(link =>
      link.addEventListener("click", () => {
        nav.classList.remove("open");
        menuButton.setAttribute("aria-expanded", "false");
      })
    );
  }

  // Automatic copyright year
  const year = document.querySelector("#year");

  if (year) {
    year.textContent = new Date().getFullYear();
  }

  // Keep contact anchors on the page so visitors see the enquiry disclosure
  // and the direct support-email option before choosing an external form.
})();
