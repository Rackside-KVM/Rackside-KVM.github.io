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
	document.querySelectorAll(".kvm, .talk, .open").forEach(function (el) {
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
})();
