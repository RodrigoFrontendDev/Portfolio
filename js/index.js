// Lets CSS hide elements that animate in, only when this script runs.
document.documentElement.classList.add("js");

const nav = document.querySelector("#nav");
const openButton = document.querySelector("#open-menu-icon");
const closeButton = document.querySelector("#close-menu-icon");
const backdrop = document.querySelector("#menu-backdrop");
const mobileMenu = window.matchMedia("(max-width: 900px)");

function setMenuOpen(isOpen) {
  if (!nav || !openButton) return;

  // The drawer can only open on an explicit button click in mobile layout.
  const shouldOpen = Boolean(isOpen && mobileMenu.matches);
  nav.classList.toggle("visible", shouldOpen);
  backdrop?.classList.toggle("visible", shouldOpen);
  document.body.classList.toggle("menu-open", shouldOpen);
  openButton.setAttribute("aria-expanded", String(shouldOpen));

  if (mobileMenu.matches) {
    nav.setAttribute("aria-hidden", String(!shouldOpen));
  } else {
    nav.removeAttribute("aria-hidden");
  }
}

openButton?.addEventListener("click", () => {
  if (!mobileMenu.matches) return;
  nav?.classList.add("menu-ready");
  setMenuOpen(true);
});

closeButton?.addEventListener("click", () => setMenuOpen(false));
backdrop?.addEventListener("click", () => setMenuOpen(false));

nav?.querySelectorAll("a").forEach((link) => {
  link.addEventListener("click", () => setMenuOpen(false));
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") setMenuOpen(false);
});

// Reset to a closed state whenever the layout crosses the mobile breakpoint.
// Enable the drawer transition on the next frame, after its hidden position is applied.
mobileMenu.addEventListener("change", (event) => {
  setMenuOpen(false);
  nav?.classList.remove("menu-ready");

  if (event.matches) {
    window.requestAnimationFrame(() => nav?.classList.add("menu-ready"));
  }
});

setMenuOpen(false);
if (mobileMenu.matches) {
  window.requestAnimationFrame(() => nav?.classList.add("menu-ready"));
}

const year = document.querySelector("#current-year");
if (year) year.textContent = String(new Date().getFullYear());


// Track the section crossing a fixed viewport line.
// This is reliable for tall sections (such as the projects grid), where
// IntersectionObserver ratios can be misleading.
const sectionLinks = [...(nav?.querySelectorAll('.nav-list a[href^="#"]') ?? [])];
const sectionTargets = sectionLinks
  .map((link) => ({
    link,
    section: document.querySelector(link.getAttribute("href")),
  }))
  .filter((item) => item.section);

function setActiveSection(sectionId) {
  for (const { link } of sectionTargets) {
    if (link.hash === `#${sectionId}`) {
      link.setAttribute("aria-current", "location");
    } else {
      link.removeAttribute("aria-current");
    }
  }
}

function updateActiveSection() {
  if (!sectionTargets.length) return;

  const activationLine = Math.min(window.innerHeight * 0.42, window.innerHeight - 120);
  let active = null;
  let lastPassed = null;

  for (const item of sectionTargets) {
    const rect = item.section.getBoundingClientRect();
    if (rect.top <= activationLine) lastPassed = item.section;
    if (rect.top <= activationLine && rect.bottom > activationLine) {
      active = item.section;
      break;
    }
  }

  // Keep the last section selected near the page bottom, after its lower
  // edge has passed the activation line.
  active ??= lastPassed;

  if (active) {
    setActiveSection(active.id);
  } else {
    for (const { link } of sectionTargets) link.removeAttribute("aria-current");
  }
}

let activeSectionFrame = 0;
function scheduleActiveSectionUpdate() {
  if (activeSectionFrame) return;
  activeSectionFrame = window.requestAnimationFrame(() => {
    activeSectionFrame = 0;
    updateActiveSection();
  });
}

window.addEventListener("scroll", scheduleActiveSectionUpdate, { passive: true });
window.addEventListener("resize", scheduleActiveSectionUpdate, { passive: true });
sectionLinks.forEach((link) => {
  link.addEventListener("click", () => setActiveSection(link.hash.slice(1)));
});
updateActiveSection();


// Project filters: hide projects outside the chosen category, and any group left empty.
const filterButtons = [...document.querySelectorAll("[data-filter]")];
const projectItems = [...document.querySelectorAll("[data-category]")];
const projectGroups = [...document.querySelectorAll("[data-project-group]")];

function applyProjectFilter(filter) {
  for (const button of filterButtons) {
    button.setAttribute("aria-pressed", String(button.dataset.filter === filter));
  }
  for (const item of projectItems) {
    // A project can belong to several categories, e.g. data-category="3d app".
    item.hidden = filter !== "all" && !item.dataset.category.split(" ").includes(filter);
  }
  for (const group of projectGroups) {
    group.hidden = !group.querySelector("[data-category]:not([hidden])");
  }
}

filterButtons.forEach((button) => {
  button.addEventListener("click", () => applyProjectFilter(button.dataset.filter));
});


// Copy-to-clipboard buttons (contact email).
document.querySelectorAll("[data-copy]").forEach((button) => {
  const label = button.querySelector("span");
  const originalLabel = label?.textContent ?? "";
  let resetTimer = 0;

  button.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(button.dataset.copy);
    } catch {
      // Clipboard unavailable (e.g. insecure context): fall back to the mail link.
      window.location.href = `mailto:${button.dataset.copy}`;
      return;
    }
    button.classList.add("is-copied");
    if (label) label.textContent = button.dataset.copiedLabel || originalLabel;
    window.clearTimeout(resetTimer);
    resetTimer = window.setTimeout(() => {
      button.classList.remove("is-copied");
      if (label) label.textContent = originalLabel;
    }, 2000);
  });
});


// Scroll reveal: stack cards fade up and their bars fill once they enter the viewport.
const revealItems = document.querySelectorAll(".reveal");
if ("IntersectionObserver" in window) {
  const revealObserver = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.classList.add("is-visible");
      revealObserver.unobserve(entry.target);
    }
  }, { rootMargin: "0px 0px -10% 0px", threshold: 0.15 });
  revealItems.forEach((item) => revealObserver.observe(item));
} else {
  revealItems.forEach((item) => item.classList.add("is-visible"));
}


// Project clips: a short recording of each live site plays while the project is hovered.
// Videos load only on first play (preload="none"), so they cost nothing until used.
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
const finePointer = window.matchMedia("(hover: hover) and (pointer: fine)");
const clips = [...document.querySelectorAll("video.clip[data-src]")];

function playClip(video) {
  if (reducedMotion.matches) return;
  if (!video.src) video.src = video.dataset.src;
  window.clearTimeout(video.rewindTimer);
  video.play().catch(() => {});
}

function stopClip(video) {
  video.pause();
  video.parentElement.classList.remove("is-playing");
  // Rewind after the fade-out, so the next hover starts from the beginning.
  video.rewindTimer = window.setTimeout(() => {
    if (video.paused && video.readyState > 0) video.currentTime = 0;
  }, 400);
}

clips.forEach((video) => {
  const media = video.parentElement;
  const host = media.closest(".case, .tile") ?? media;
  const bar = media.querySelector(".clip-bar");

  video.addEventListener("playing", () => media.classList.add("is-playing"));
  video.addEventListener("timeupdate", () => {
    if (video.duration) bar?.style.setProperty("--p", String(video.currentTime / video.duration));
  });

  host.addEventListener("pointerenter", (event) => {
    if (event.pointerType === "mouse") playClip(video);
  });
  host.addEventListener("pointerleave", (event) => {
    if (event.pointerType === "mouse") stopClip(video);
  });
});

// Touch screens have no hover: play a project's clip while it is mostly on screen.
if (!finePointer.matches && "IntersectionObserver" in window) {
  const clipObserver = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      const video = entry.target.querySelector("video.clip");
      if (entry.isIntersecting) playClip(video);
      else stopClip(video);
    }
  }, { threshold: 0.6 });
  clips
    .map((video) => video.parentElement)
    .filter((media) => !media.classList.contains("shot"))
    .forEach((media) => clipObserver.observe(media));
}


// Project screenshots tilt slightly toward the pointer, with a soft glare.
if (finePointer.matches) {
  document.querySelectorAll(".case-media").forEach((media) => {
    const host = media.closest(".case");
    host.addEventListener("pointermove", (event) => {
      if (reducedMotion.matches) return;
      const rect = media.getBoundingClientRect();
      const x = Math.min(Math.max((event.clientX - rect.left) / rect.width, 0), 1);
      const y = Math.min(Math.max((event.clientY - rect.top) / rect.height, 0), 1);
      media.classList.add("is-tilting");
      media.style.setProperty("--ry", `${((x - 0.5) * 7).toFixed(2)}deg`);
      media.style.setProperty("--rx", `${((0.5 - y) * 5).toFixed(2)}deg`);
      media.style.setProperty("--gx", `${(x * 100).toFixed(1)}%`);
      media.style.setProperty("--gy", `${(y * 100).toFixed(1)}%`);
    });
    host.addEventListener("pointerleave", () => {
      media.classList.remove("is-tilting");
      media.style.setProperty("--rx", "0deg");
      media.style.setProperty("--ry", "0deg");
    });
  });
}


// Stack cards: a soft light follows the pointer.
document.querySelectorAll(".stack-group").forEach((card) => {
  card.addEventListener("pointermove", (event) => {
    const rect = card.getBoundingClientRect();
    card.style.setProperty("--mx", `${event.clientX - rect.left}px`);
    card.style.setProperty("--my", `${event.clientY - rect.top}px`);
  });
});
