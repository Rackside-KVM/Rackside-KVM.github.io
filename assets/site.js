// Motion with a purpose: the front screen tour, the update demo and the diagrams only move while they
// are on screen, and with "reduce motion" they show their end state and wait for a tap.
(function () {
	"use strict";
	var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

	// Mark sections as on screen (diagrams flow only then); some only need it once.
	function watch(el, onChange) {
		if (!("IntersectionObserver" in window)) { onChange(true); return; }
		new IntersectionObserver(function (entries) {
			entries.forEach(function (en) { onChange(en.isIntersecting); });
		}, { threshold: 0.25 }).observe(el);
	}
	// "inview" while on screen (the lines flow only then), "seen" from the first time on (strike-throughs).
	document.querySelectorAll(".kvm, .talk, .open, .bento").forEach(function (el) {
		if (reduce) el.classList.add("seen");
		watch(el, function (on) {
			el.classList.toggle("inview", on);
			if (on) el.classList.add("seen");
		});
	});

	// Front screen tour: real screens from the simulator, one every few seconds.
	var tour = document.querySelector("[data-tour]");
	if (tour) {
		var tabs = Array.prototype.slice.call(tour.querySelectorAll("[role=tab]"));
		var cap = tour.querySelector(".tour-cap");
		var toggle = tour.querySelector("[data-toggle]");
		var ms = 6000, timer = 0, current = 0, paused = reduce, visible = true, hovered = false;
		tour.style.setProperty("--tour-ms", ms + "ms");

		var show = function (i, focus) {
			current = (i + tabs.length) % tabs.length;
			tabs.forEach(function (tab, k) {
				var on = k === current;
				tab.setAttribute("aria-selected", on ? "true" : "false");
				tab.tabIndex = on ? 0 : -1;
				var img = document.getElementById(tab.getAttribute("aria-controls"));
				img.classList.toggle("on", on);
				if (on) img.removeAttribute("aria-hidden"); else img.setAttribute("aria-hidden", "true");
			});
			cap.textContent = tabs[current].getAttribute("data-cap");
			if (focus) tabs[current].focus();
			restart();
		};
		var running = function () { return !paused && visible && !hovered; };
		var restart = function () {
			clearTimeout(timer);
			// Restart the progress line on the current tab.
			tour.classList.remove("playing");
			void tour.offsetWidth;
			tour.classList.toggle("playing", !paused);
			tour.classList.toggle("hold", !running());
			if (running()) timer = setTimeout(function () { show(current + 1); }, ms);
		};
		var hold = function () {
			// Hovering or leaving the screen freezes the line where it is; coming back restarts the screen.
			clearTimeout(timer);
			tour.classList.toggle("hold", !running());
			if (running()) restart();
		};
		var setPaused = function (p) {
			paused = p;
			tour.classList.toggle("paused", p);
			toggle.setAttribute("aria-label", tour.getAttribute(p ? "data-play" : "data-pause"));
			restart();
		};

		tabs.forEach(function (tab, k) {
			tab.addEventListener("click", function () { show(k); });
			tab.addEventListener("keydown", function (ev) {
				var d = { ArrowRight: 1, ArrowLeft: -1 }[ev.key];
				if (d) { ev.preventDefault(); show(current + d, true); }
				if (ev.key === "Home") { ev.preventDefault(); show(0, true); }
				if (ev.key === "End") { ev.preventDefault(); show(tabs.length - 1, true); }
			});
		});
		toggle.addEventListener("click", function () { setPaused(!paused); });
		tour.addEventListener("mouseenter", function () { hovered = true; hold(); });
		tour.addEventListener("mouseleave", function () { hovered = false; hold(); });
		watch(tour, function (on) { visible = on && !document.hidden; hold(); });
		document.addEventListener("visibilitychange", function () { visible = !document.hidden; hold(); });
		setPaused(paused);
	}

	// Update demo: download and check, trial start, then the ending picked by the reader.
	var upd = document.querySelector("[data-upd]");
	if (upd) {
		var outs = Array.prototype.slice.call(upd.querySelectorAll("[data-out]"));
		var steps = [700, 2600, 2400]; // time spent in stage 0, 1 and 2
		var timers = [], played = false;
		var stage = function (s) { upd.setAttribute("data-stage", String(s)); };
		var play = function () {
			timers.forEach(clearTimeout);
			timers = [];
			if (reduce) { stage(3); return; }
			stage(0);
			var at = 0;
			steps.forEach(function (d, k) {
				at += d;
				timers.push(setTimeout(function () { stage(k + 1); }, at));
			});
		};
		outs.forEach(function (b) {
			b.addEventListener("click", function () {
				var o = b.getAttribute("data-out");
				outs.forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
				upd.setAttribute("data-outcome", o);
				play();
			});
		});
		upd.querySelector("[data-replay]").addEventListener("click", play);
		// Play once, the first time the demo is on screen.
		if (!reduce) stage(0);
		watch(upd, function (on) { if (on && !played) { played = true; play(); } });
	}
	// Releases: the visitor's browser asks GitHub's public API (no cookies, no referrer) and lists the
	// versions that have an image, newest first. Text from GitHub goes in as text, never as HTML. The
	// answer is kept for ten minutes in this tab, since GitHub allows 60 questions an hour per address.
	var rel = document.querySelector("[data-releases]");
	if (rel && window.fetch) {
		var T = JSON.parse(rel.getAttribute("data-t"));
		var repo = rel.getAttribute("data-releases");
		var KEY = "rackside-releases", TTL = 600000;
		var el = function (tag, cls, text) {
			var n = document.createElement(tag);
			if (cls) n.className = cls;
			if (text != null) n.textContent = text;
			return n;
		};
		var size = function (b) { return b >= 1e9 ? (b / 1e9).toFixed(1) + " GB" : Math.round(b / 1e6) + " MB"; };
		var date = function (iso) {
			return new Date(iso).toLocaleDateString(document.documentElement.lang, { day: "numeric", month: "short", year: "numeric" });
		};
		var find = function (r, end) { return r.assets.filter(function (a) { return a.name.slice(-end.length) === end; })[0]; };
		// semantic-release's notes: "### Features" groups, "* **scope:** text ([abc1234](link))" items.
		var notes = function (body) {
			var groups = [], g = null;
			(body || "").split("\n").forEach(function (line) {
				var h = /^#{3,}\s+(.+)/.exec(line), i = /^\s*[*-]\s+(.+)/.exec(line);
				if (h) { g = { name: T.groups[h[1].trim()] || h[1].trim(), items: [] }; groups.push(g); }
				else if (i && g) {
					var text = i[1].replace(/\s*\(\[[0-9a-f]{7,40}\]\([^)]*\)\)\s*$/, "");
					var scope = /^\*\*([^*]+):\*\*\s*/.exec(text);
					if (scope) text = text.slice(scope[0].length);
					text = text.replace(/\[([^\]]*)\]\([^)]*\)/g, "$1").replace(/\*\*([^*]+)\*\*/g, "$1").replace(/`([^`]*)`/g, "$1");
					g.items.push({ scope: scope ? scope[1] : "", text: text });
				}
			});
			return groups.filter(function (x) { return x.items.length; });
		};
		var fill = function (n, it) {
			if (it.scope) n.appendChild(el("code", null, it.scope));
			n.appendChild(document.createTextNode(it.text));
			return n;
		};
		var show = function (list) {
			var ok = list.filter(function (r) { return !r.draft && !r.prerelease && find(r, ".squashfs"); });
			rel.textContent = "";
			if (!ok.length) { rel.appendChild(el("p", "rel-wait", T.none)); return; }
			var r = ok[0], v = r.tag_name.replace(/^v/, "");
			var card = el("article", "card rel-latest");
			var top = el("div", "rel-top");
			top.appendChild(el("span", "tape", T.latest));
			top.appendChild(el("span", "lbl", date(r.published_at)));
			var sig = el("span", "rel-sig");
			var led = el("i", find(r, ".sig") ? "led g" : "led a");
			led.setAttribute("aria-hidden", "true");
			sig.appendChild(led);
			sig.appendChild(document.createTextNode(find(r, ".sig") ? T.signed : T.unsigned));
			top.appendChild(sig);
			card.appendChild(top);
			card.appendChild(el("h3", "rel-v", v));
			var ns = el("div", "rel-notes");
			notes(r.body).forEach(function (g) {
				var col = el("div");
				col.appendChild(el("span", "lbl", g.name));
				var ul = el("ul");
				g.items.forEach(function (it) { ul.appendChild(fill(el("li"), it)); });
				col.appendChild(ul);
				ns.appendChild(col);
			});
			card.appendChild(ns);
			var btns = el("div", "btns");
			[[".squashfs", T.image, "btn pri"], ["-boot.img", T.boot, "btn sec"], ["-sources.tar", T.sources, "btn sec"]].forEach(function (b) {
				var a = find(r, b[0]);
				if (!a) return;
				var link = el("a", b[2] + " small", b[1] + " · " + size(a.size));
				link.href = a.browser_download_url;
				btns.appendChild(link);
			});
			var more = el("a", "btn sec small", T.notes);
			more.href = r.html_url;
			btns.appendChild(more);
			card.appendChild(btns);
			rel.appendChild(card);
			if (ok.length > 1) {
				var ol = el("ol", "rel-list");
				ok.slice(1, 6).forEach(function (o) {
					var li = el("li");
					li.appendChild(el("span", "v", o.tag_name.replace(/^v/, "")));
					li.appendChild(el("span", "d", date(o.published_at)));
					var first = notes(o.body)[0], s = el("span", "s");
					if (first) fill(s, first.items[0]);
					li.appendChild(s);
					var a = el("a", null, T.notes);
					a.href = o.html_url;
					li.appendChild(a);
					ol.appendChild(li);
				});
				rel.appendChild(ol);
			}
		};
		var cached = null;
		try { cached = JSON.parse(sessionStorage.getItem(KEY)); } catch (err) { cached = null; }
		if (cached && Date.now() - cached.t < TTL) {
			show(cached.list);
		} else {
			fetch("https://api.github.com/repos/" + repo + "/releases?per_page=30", {
				headers: { Accept: "application/vnd.github+json" }, credentials: "omit", referrerPolicy: "no-referrer"
			}).then(function (res) {
				if (!res.ok) throw new Error(res.status);
				return res.json();
			}).then(function (list) {
				try { sessionStorage.setItem(KEY, JSON.stringify({ t: Date.now(), list: list })); } catch (err) { /* private mode */ }
				show(list);
			}).catch(function () {
				if (cached) { show(cached.list); return; }
				rel.textContent = "";
				rel.appendChild(el("p", "rel-wait", T.fail));
			});
		}
	}
})();
