(() => {
  const scenes = Array.from(document.querySelectorAll(".scene"));
  const slideNav = document.getElementById("slide-nav");
  const links = Array.from(slideNav.querySelectorAll("a"));
  const notes = document.getElementById("measurement-notes");
  const modeButton = document.getElementById("mode");
  const backButton = document.getElementById("previous");
  const nextButton = document.getElementById("next");
  const homeButton = document.getElementById("return-to-slides");
  const liveText = document.getElementById("announcement");
  const ids = scenes.map(scene => scene.id);
  let current = 0;
  let reading = false;
  let renderedHash;

  function address() {
    const hash = location.hash.slice(1);
    if (hash === notes.id) return { reading: true, index: current, notes: true };
    const read = hash.startsWith("read-");
    const index = ids.indexOf(read ? hash.slice(5) : hash);
    return { reading: read, index: index < 0 ? 0 : index, notes: false };
  }

  function show(focus) {
    const state = address();
    current = state.index;
    reading = state.reading;
    renderedHash = location.hash;
    document.body.classList.toggle("talk", !reading);
    scenes.forEach((scene, i) => {
      scene.hidden = !reading && current !== i;
      if (i === current) links[i].setAttribute("aria-current", "step");
      else links[i].removeAttribute("aria-current");
    });
    slideNav.hidden = reading;
    notes.hidden = !reading;
    notes.open = state.notes;
    homeButton.hidden = !reading;
    modeButton.hidden = false;
    modeButton.textContent = reading ? "Present" : "Read all";
    backButton.disabled = current === 0;
    nextButton.disabled = current === scenes.length - 1;
    const heading = scenes[current].querySelector("h1, h2");
    const target = state.notes ? notes.querySelector("summary") : heading;
    liveText.textContent = reading ? "" : "Slide " + (current + 1) + " of " + scenes.length + ". " + heading.textContent;
    if (focus) target.focus({ preventScroll: true });
    if (state.notes) notes.scrollIntoView({ block: "start" });
    else if (reading && current > 0) scenes[current].scrollIntoView({ block: "start" });
    else window.scrollTo(0, 0);
  }

  function go(hash) {
    if (location.hash !== "#" + hash) history.pushState(null, "", "#" + hash);
    show(true);
  }

  function move(by) {
    const index = current + by;
    if (index >= 0 && index < ids.length) go(ids[index]);
  }

  function toggleMode() {
    go((reading ? "" : "read-") + ids[current]);
  }

  links.forEach((link, i) => link.addEventListener("click", event => {
    if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
    event.preventDefault();
    go(ids[i]);
  }));
  backButton.addEventListener("click", () => move(-1));
  nextButton.addEventListener("click", () => move(1));
  modeButton.addEventListener("click", toggleMode);
  document.getElementById("references-link").addEventListener("click", event => {
    if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
    event.preventDefault();
    go(notes.id);
  });
  homeButton.addEventListener("click", () => go(ids[current]));
  document.querySelector(".skip").addEventListener("click", event => {
    event.preventDefault();
    document.getElementById("main").focus();
  });
  window.addEventListener("hashchange", () => {
    if (renderedHash !== location.hash) show(false);
  });
  window.addEventListener("popstate", () => {
    if (renderedHash !== location.hash) show(false);
  });
  document.addEventListener("keydown", event => {
    const target = event.target instanceof Element ? event.target : document.body;
    if (event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey ||
        target.closest("input, textarea, select, [contenteditable=true]")) return;
    if (event.key === "Escape" && !reading) {
      event.preventDefault();
      toggleMode();
      return;
    }
    if (reading) return;
    const space = event.key === " " && !target.closest("a, button, summary");
    if (event.key === "ArrowRight" || space) {
      event.preventDefault();
      move(1);
    } else if (event.key === "ArrowLeft") {
      event.preventDefault();
      move(-1);
    }
  });
  show(false);
})();
