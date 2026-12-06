(() => {
  const dialog = document.createElement("dialog");
  if (typeof dialog.showModal !== "function") return;

  const english = document.documentElement.lang.startsWith("en");
  dialog.className = "image-preview";
  dialog.setAttribute("aria-label", english ? "Image preview" : "圖片預覽");
  dialog.innerHTML = `
    <div class="image-preview__toolbar">
      <button type="button" autofocus><span aria-hidden="true">←</span> ${english ? "Back" : "返回"}</button>
      <a target="_blank" rel="noopener">${english ? "Open original" : "開啟原圖"} <span aria-hidden="true">↗</span></a>
    </div>
    <div class="image-preview__stage"><img alt=""></div>
  `;
  document.body.append(dialog);

  const back = dialog.querySelector("button");
  const original = dialog.querySelector("a");
  const image = dialog.querySelector("img");
  let opener;

  back.addEventListener("click", () => dialog.close());
  dialog.addEventListener("close", () => {
    opener?.focus({ preventScroll: true });
  });

  for (const link of document.querySelectorAll("a[data-image-preview]")) {
    const thumbnail = link.querySelector("img");
    link.setAttribute("aria-haspopup", "dialog");
    link.addEventListener("click", (event) => {
      if (event.defaultPrevented || event.button !== 0 ||
          event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;

      event.preventDefault();
      opener = link;
      image.alt = thumbnail.alt;
      image.src = link.href;
      original.href = link.href;
      dialog.showModal();
    });
  }
})();
