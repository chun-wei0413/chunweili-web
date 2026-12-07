(() => {
  const dialog = document.createElement("dialog");
  if (typeof dialog.showModal !== "function") return;

  const labels = document.documentElement.lang.startsWith("en")
    ? {
        preview: "Image preview", back: "Back", original: "Open original",
        zoom: "Zoom controls", out: "Zoom out", in: "Zoom in", reset: "Fit to screen",
        stage: "Zoomed image. Scroll or drag to move around.",
      }
    : {
        preview: "圖片預覽", back: "返回", original: "開啟原圖",
        zoom: "縮放控制", out: "縮小", in: "放大", reset: "符合視窗",
        stage: "已放大的圖片，可捲動或拖曳查看。",
      };
  dialog.className = "image-preview";
  dialog.setAttribute("aria-label", labels.preview);
  dialog.innerHTML = `
    <div class="image-preview__toolbar">
      <button type="button" autofocus><span aria-hidden="true">←</span> ${labels.back}</button>
      <div class="image-preview__zoom" role="group" aria-label="${labels.zoom}">
        <button type="button" data-zoom="out" aria-label="${labels.out}">−</button>
        <button type="button" data-zoom="reset" aria-label="${labels.reset}">100%</button>
        <button type="button" data-zoom="in" aria-label="${labels.in}">+</button>
      </div>
      <a target="_blank" rel="noopener">${labels.original} <span aria-hidden="true">↗</span></a>
    </div>
    <div class="image-preview__stage" role="region" aria-label="${labels.stage}">
      <img alt="" draggable="false">
    </div>
  `;
  document.body.append(dialog);

  const back = dialog.querySelector("[autofocus]");
  const original = dialog.querySelector("a");
  const stage = dialog.querySelector(".image-preview__stage");
  const image = dialog.querySelector("img");
  const zoomOut = dialog.querySelector('[data-zoom="out"]');
  const zoomIn = dialog.querySelector('[data-zoom="in"]');
  const reset = dialog.querySelector('[data-zoom="reset"]');
  const scales = [1, 1.5, 2, 3, 4, 6, 8];
  let opener;
  let level = 0;
  let drag;

  function updateControls() {
    zoomOut.setAttribute("aria-disabled", String(level === 0));
    zoomIn.setAttribute("aria-disabled", String(!image.complete || !image.naturalWidth || level === scales.length - 1));
    reset.setAttribute("aria-disabled", String(level === 0));
    const percentage = `${scales[level] * 100}%`;
    reset.textContent = percentage;
    reset.setAttribute("aria-label", `${labels.reset} (${percentage})`);
  }

  function setZoom(nextLevel) {
    if (!dialog.open || !image.complete || !image.naturalWidth || nextLevel < 0 || nextLevel >= scales.length) return;

    const before = image.getBoundingClientRect();
    const viewport = stage.getBoundingClientRect();
    const centerX = viewport.left + stage.clientWidth / 2;
    const centerY = viewport.top + stage.clientHeight / 2;
    const fractionX = (centerX - before.left) / before.width;
    const fractionY = (centerY - before.top) / before.height;

    level = nextLevel;
    stage.toggleAttribute("data-zoomed", level > 0);
    if (level > 0) {
      stage.tabIndex = 0;
      const fitWidth = Math.min(image.naturalWidth, stage.clientWidth,
        stage.clientHeight * image.naturalWidth / image.naturalHeight);
      image.style.width = `${fitWidth * scales[level]}px`;
      const after = image.getBoundingClientRect();
      stage.scrollLeft += after.left + fractionX * after.width - centerX;
      stage.scrollTop += after.top + fractionY * after.height - centerY;
    } else {
      stage.removeAttribute("tabindex");
      image.style.removeProperty("width");
      stage.scrollTo(0, 0);
    }
    updateControls();
  }

  back.addEventListener("click", () => dialog.close());
  zoomOut.addEventListener("click", () => setZoom(level - 1));
  zoomIn.addEventListener("click", () => setZoom(level + 1));
  reset.addEventListener("click", () => setZoom(0));
  image.addEventListener("load", updateControls);
  image.addEventListener("error", updateControls);
  window.addEventListener("resize", () => {
    if (level > 0) setZoom(level);
  });

  // Touch users pan with native scrolling. Mouse users can grab the image.
  stage.addEventListener("pointerdown", (event) => {
    if (level === 0 || event.pointerType !== "mouse" || event.button !== 0 || event.target !== image) return;
    stage.setPointerCapture(event.pointerId);
    drag = { x: event.clientX, y: event.clientY, left: stage.scrollLeft, top: stage.scrollTop };
    stage.setAttribute("data-dragging", "");
  });
  stage.addEventListener("pointermove", (event) => {
    if (!drag) return;
    stage.scrollLeft = drag.left + drag.x - event.clientX;
    stage.scrollTop = drag.top + drag.y - event.clientY;
  });
  stage.addEventListener("lostpointercapture", () => {
    drag = null;
    stage.removeAttribute("data-dragging");
  });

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
      level = 0;
      stage.removeAttribute("data-zoomed");
      stage.removeAttribute("tabindex");
      image.style.removeProperty("width");
      dialog.showModal();
      updateControls();
    });
  }
})();
