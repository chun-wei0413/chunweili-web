const year = document.querySelector("#year");
if (year) year.textContent = String(new Date().getFullYear());

function redirectLegacyJournalLink() {
  if (window.location.hash === "#journal") {
    window.location.replace(document.querySelector(".side-nav a[href*='pages/journal']").href);
  }
}
window.addEventListener("hashchange", redirectLegacyJournalLink);
redirectLegacyJournalLink();
