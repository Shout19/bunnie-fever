// bunnie-fever for Spotify: adds the decoration layers and lets the bunnies
// dance only while music plays.
(function bunnieFever() {
	if (!window.Spicetify?.Player?.addEventListener || !document.body) {
		setTimeout(bunnieFever, 300);
		return;
	}

	// Stage in lock screen coordinates (2560 x 1440), scaled like there: it fills the window.
	const scale = () =>
		document.documentElement.style.setProperty("--bf-scale", Math.max(innerWidth / 2560, innerHeight / 1440));
	addEventListener("resize", scale);
	scale();

	const layer = (id, html) => {
		if (document.getElementById(id)) return;
		const el = document.createElement("div");
		el.id = id;
		el.setAttribute("aria-hidden", "true");
		el.innerHTML = html;
		document.body.appendChild(el);
	};

	// Above everything, clicks go through: stars like stickers on the corners of the
	// main view, sparkles in the top bar and the lying bunny on the player bar.
	layer(
		"bf-front",
		'<i class="bf-star bf-big"></i><i class="bf-star bf-small"></i>' +
			'<i class="bf-sparkle bf-s1"></i><i class="bf-sparkle bf-s2"></i>' +
			'<i class="bf-bunny bf-rest"></i>'
	);
	// Only with the Full App Display extension: the stage of the lock screen.
	layer(
		"bf-fad",
		'<div class="bf-stage">' +
			'<i class="bf-star bf-a"></i><i class="bf-star bf-b"></i><i class="bf-star bf-c"></i><i class="bf-star bf-d"></i>' +
			'<i class="bf-sparkle bf-s1"></i><i class="bf-sparkle bf-s2"></i><i class="bf-sparkle bf-s3"></i><i class="bf-sparkle bf-s4"></i>' +
			'<i class="bf-bunny bf-stand"></i><i class="bf-bunny bf-rest"></i>' +
			"</div>"
	);

	// Where the player bar and the main view are, as CSS variables for the decoration.
	const measure = () => {
		const bar = document.querySelector(".Root__now-playing-bar");
		const main = document.querySelector(".Root__main-view");
		if (!bar || !main) return setTimeout(measure, 500);
		const s = document.documentElement.style;
		const update = () => {
			const m = main.getBoundingClientRect();
			s.setProperty("--bf-bar", innerHeight - bar.getBoundingClientRect().top + "px");
			s.setProperty("--bf-ml", m.left + "px");
			s.setProperty("--bf-mr", innerWidth - m.right + "px");
			s.setProperty("--bf-mt", m.top + "px");
			s.setProperty("--bf-mb", innerHeight - m.bottom + "px");
		};
		const watch = new ResizeObserver(update);
		watch.observe(bar);
		watch.observe(main);
		addEventListener("resize", update);
		update();
	};
	measure();

	const playing = () => document.body.classList.toggle("bf-playing", !!Spicetify.Player.isPlaying());
	Spicetify.Player.addEventListener("onplaypause", playing);
	Spicetify.Player.addEventListener("songchange", playing);
	playing();
})();
