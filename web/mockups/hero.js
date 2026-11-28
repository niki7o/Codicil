/* Home hero: the two sheets separate once on load, then tilt gently toward the pointer. Off under reduced motion. */
(function () {
  "use strict";
  const stack = document.getElementById("stack"), stage = document.getElementById("stage");
  if (!stack || matchMedia("(prefers-reduced-motion: reduce)").matches || matchMedia("(max-width: 980px)").matches) return;
  stack.style.setProperty("--sep", "0.15");
  stack.querySelector(".circled path").style.setProperty("--draw", "260");
  requestAnimationFrame(() => requestAnimationFrame(() => {
    stack.style.setProperty("--sep", "1");
    stack.querySelector(".circled path").style.setProperty("--draw", "0");
  }));
  let raf = 0;
  stage.closest(".hero3d").addEventListener("pointermove", (e) => {
    if (raf) return;
    raf = requestAnimationFrame(() => {
      raf = 0;
      const r = stage.getBoundingClientRect();
      const x = (e.clientX - (r.left + r.width / 2)) / r.width, y = (e.clientY - (r.top + r.height / 2)) / r.height;
      stack.style.setProperty("--ry", `${-22 + Math.max(-1, Math.min(1, x)) * 8}deg`);
      stack.style.setProperty("--rx", `${14 - Math.max(-1, Math.min(1, y)) * 6}deg`);
    });
  });
  stage.closest(".hero3d").addEventListener("pointerleave", () => { stack.style.removeProperty("--ry"); stack.style.removeProperty("--rx"); });
})();
