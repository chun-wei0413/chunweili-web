const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
const year = document.querySelector("#year");
if (year) year.textContent = String(new Date().getFullYear());

for (const branch of document.querySelectorAll(".skill-branch")) {
  const summary = branch.querySelector("summary");
  const content = branch.querySelector(".skill-branch-content");
  if (!summary || !content || !content.animate) continue;

  let motion;
  let expanded = branch.open;

  summary.addEventListener("click", (event) => {
    event.preventDefault();
    if (!motion) expanded = branch.open;
    expanded = !expanded;

    const fromHeight = branch.open ? content.getBoundingClientRect().height : 0;
    const fromOpacity = branch.open ? getComputedStyle(content).opacity : 0;
    motion?.cancel();
    motion = undefined;

    if (reducedMotion.matches) {
      branch.open = expanded;
      delete branch.dataset.transition;
      return;
    }

    if (expanded) branch.open = true;
    branch.dataset.transition = expanded ? "opening" : "closing";
    const toHeight = expanded ? content.getBoundingClientRect().height : 0;
    motion = content.animate(
      [
        { height: `${fromHeight}px`, opacity: fromOpacity },
        { height: `${toHeight}px`, opacity: expanded ? 1 : 0 },
      ],
      { duration: expanded ? 360 : 260, easing: "cubic-bezier(.22,.8,.3,1)", fill: "both" },
    );

    const running = motion;
    running.onfinish = () => {
      if (motion !== running) return;
      branch.open = expanded;
      delete branch.dataset.transition;
      motion = undefined;
      running.cancel();
    };
  });
}
