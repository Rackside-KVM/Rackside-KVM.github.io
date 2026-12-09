# Website

The project's landing page, served by GitHub Pages at https://rackside-kvm.github.io/.

Plain files, no build on the server: `build.py` writes `index.html` (English) and `pt/index.html`
(Portuguese) from one template. Change the text there, run `python3 build.py`, commit both.

The guides under `docs/` and `pt/docs/` come from `docs/user` in the OS repository, where they are written
and versioned with the firmware. `python3 docs.py [<that folder>]` (default: a checkout of the OS
repository beside this one) writes each guide as a page and as Markdown, `llms.txt` and `llms-full.txt`
for AI assistants, the search index, and `install.sh`, the installer for GL.iNet's firmware (from
`scripts/installer` there). Do not edit the generated files; change the guide and run it
again. The design is the "Website: docs page" board.

- The design is the "Website: landing page" board of the project's design canvas, in the same design
  system as the app and the front screen.
- The front screen pictures in `assets/screens/` come from the screen simulator in the OS repository
  (`make sim`), in English and Portuguese.
- `assets/site.js` runs the front screen tour, the update demo and the diagrams. They move only while on
  screen, and with "reduce motion" they show their end state. Without script the page still reads in full.
- The releases section is the one third-party request: the visitor's browser asks GitHub's public API
  for the releases (no cookies, no referrer, kept ten minutes in the tab) and lists those with an image.
  The page says so under the list. Without script it shows a link to the releases on GitHub.
- Fonts are served with the site (no other third-party requests): Space Grotesk, JetBrains Mono and Inter,
  under the SIL Open Font License (texts in `assets/fonts/`).
