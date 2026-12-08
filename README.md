# Website

The project's landing page, served by GitHub Pages at https://rackside-kvm.github.io/.

Plain files, no build on the server: `build.py` writes `index.html` (English) and `pt/index.html`
(Portuguese) from one template. Change the text there, run `python3 build.py`, commit both.

- The design is the "Website: landing page" board of the project's design canvas, in the same design
  system as the app and the front screen.
- The front screen pictures come from the screen simulator in the OS repository (`make sim`).
- Fonts are served with the site (no third-party requests): Space Grotesk, JetBrains Mono and Inter,
  under the SIL Open Font License (texts in `assets/fonts/`).
