# bibliorbit-web

The public site of BibliOrbit, <https://bibliorbit.gincol.com>: home, privacy policy and support,
in Spanish, English, French, German, Italian and Brazilian Portuguese. The App Store listing links to its privacy and support pages.

- `src/`: one layout, `site.json` (routes, contact, the strings of the layout) and every page in
  every language.
- `static/`: copied as it is (styles, pictures, icons, `CNAME`, the not-found page).
- `python3 build.py` writes the site into `docs/`, which GitHub Pages serves from `main`;
  `docs/` is committed.
- `python3 -m http.server -d docs 8000` to look at it; `scripts/check.sh` before every commit
  (the same check runs on every push and pull request).

Pictures of the app come from its own captures of the sample library: never from anyone's
documents.
