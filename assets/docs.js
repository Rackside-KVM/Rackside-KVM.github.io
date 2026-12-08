// Docs: search over a small index built with the site, the section of the page in view, and the guide
// list folded on a phone. Without script the guides, the list and the sections still work as links.
(() => {
  const body = document.body;
  const side = document.querySelector(".side");
  const phone = matchMedia("(max-width:860px)");
  const fold = () => { if (side) side.open = !phone.matches; };
  fold();
  phone.addEventListener("change", fold);

  // Search: words of the query must all appear; titles and headings count more than the text.
  const q = document.getElementById("q"), box = document.getElementById("results");
  const hits = document.getElementById("hits"), count = document.getElementById("count");
  let index = null;
  const norm = (s) => s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  const load = () => index || (index = fetch(`/docs/search-${body.dataset.lang}.json`).then((r) => r.json()).catch(() => []));
  const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  async function search() {
    const words = norm(q.value).split(/\s+/).filter((w) => w.length > 1);
    if (!words.length) { box.hidden = true; return; }
    const list = await load();
    const found = list.map((g) => {
      const t = norm(g.t), h = norm(g.h.join(" ")), x = norm(g.d + " " + g.x);
      let score = 0;
      for (const w of words) {
        const s = (t.includes(w) ? 6 : 0) + (h.includes(w) ? 3 : 0) + (x.includes(w) ? 1 : 0);
        if (!s) return null;
        score += s;
      }
      return { g, score };
    }).filter(Boolean).sort((a, b) => b.score - a.score);
    hits.innerHTML = found.map(({ g }) => `<a href="${esc(g.u)}">${esc(g.t)}<span>${esc(g.d)}</span></a>`).join("");
    count.textContent = found.length ? body.dataset.results.replace("{n}", found.length) : body.dataset.none;
    box.hidden = false;
  }
  if (q) {
    q.addEventListener("input", search);
    q.addEventListener("focus", load, { once: true });
    q.addEventListener("keydown", (e) => {
      if (e.key === "Escape") { q.value = ""; box.hidden = true; }
      if (e.key === "Enter") { const a = hits.querySelector("a"); if (a) location.href = a.href; }
    });
    document.addEventListener("keydown", (e) => {
      const t = e.target;
      if (e.key === "/" && !(t instanceof HTMLInputElement || t instanceof HTMLTextAreaElement)) {
        e.preventDefault();
        if (side) side.open = true;
        q.focus();
      }
    });
  }

  // The section in view lights up in "On this page".
  const links = [...document.querySelectorAll(".toc-list .list a")];
  const heads = links.map((a) => document.getElementById(a.hash.slice(1))).filter(Boolean);
  if (heads.length && "IntersectionObserver" in window) {
    const seen = new Set();
    const mark = () => {
      const first = heads.find((h) => seen.has(h)) || null;
      if (!first) return;
      links.forEach((a) => a.classList.toggle("on", a.hash === "#" + first.id));
    };
    const io = new IntersectionObserver((es) => {
      es.forEach((e) => (e.isIntersecting ? seen.add(e.target) : seen.delete(e.target)));
      mark();
    }, { rootMargin: "0px 0px -60% 0px" });
    heads.forEach((h) => io.observe(h));
    links[0].classList.add("on");
  }
})();
