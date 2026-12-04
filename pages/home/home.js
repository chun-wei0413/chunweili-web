const year = document.querySelector("#year");
if (year) year.textContent = String(new Date().getFullYear());

const languageLinks = document.querySelectorAll(".language-nav a");
const sectionHashes = new Set(["#home", "#education", "#projects", "#research"]);
function syncNavigation() {
  const hash = window.location.hash;
  if (hash === "#journal") {
    window.location.replace(document.querySelector(".side-nav a[href*='pages/journal']").href);
    return;
  }
  for (const link of languageLinks) {
    const base = link.getAttribute("href").split("#")[0];
    link.setAttribute("href", base + (sectionHashes.has(hash) ? hash : ""));
  }
}
window.addEventListener("hashchange", syncNavigation);
syncNavigation();
