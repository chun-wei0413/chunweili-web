(() => {
  const languageLinks = document.querySelectorAll(".language-nav a[hreflang]");

  function currentSectionHash() {
    const hash = window.location.hash;
    try {
      return document.getElementById(decodeURIComponent(hash.slice(1))) ? hash : "";
    } catch {
      return "";
    }
  }

  function syncLanguageLinks() {
    const hash = currentSectionHash();
    for (const link of languageLinks) {
      const base = link.getAttribute("href").split("#", 1)[0];
      link.setAttribute("href", base + hash);
    }
  }

  window.addEventListener("hashchange", syncLanguageLinks);
  syncLanguageLinks();
})();
