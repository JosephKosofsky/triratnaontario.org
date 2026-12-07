# triratnaontario.org

The website of the Triratna Buddhist Community Ontario, rebuilt in December 2026 from the original site at triratnabuddhistcommunityontario.com (archived separately in `triratna-ontario-original-site`).

A plain static site: hand-written HTML and CSS, one tiny inline script (the click-to-play YouTube embeds on the Media page), self-hosted fonts, and responsive WebP/JPEG images. No framework, no build tools beyond one Python script.

## Structure

```
site/                  the finished website (publish this folder)
  index.html           home: welcome, most recent events, places, questions
  events.htm           autumn 2025, Toronto 2023 report, spring 2022, retreat photos
  harshaprabha.htm     biography
  news.htm             photo archive from 2004, news 2010-2017, how to support, archive
  media.htm            two YouTube videos
  links.htm            Triratna centres in Canada, the USA and the UK
  retreats.htm         redirect to events.htm (the old site linked to it but it never existed)
  404.html
  assets/site.css      all styles (generated: see src/)
  assets/img/          optimised images (WebP + JPEG, several widths), emblem, favicon, Open Graph image
  assets/fonts/        Vollkorn 600, Hanken Grotesk, Newsreader (SIL Open Font License)
  docs/, pics/         event posters (PDF), kept at their original paths
  CNAME                triratnaontario.org (GitHub Pages custom domain)
  robots.txt, sitemap.xml, _redirects (Netlify)
src/
  build_site.py        generates site/ - all page text lives here
  site-head.css        design stamp and notes
  tokens.css           colour, type and spacing tokens
  base.css             base rules
  site.css             page styles
  fonts/, yt/          font files and video thumbnails copied into site/
netlify.toml           Netlify: publish site/, no build command
```

## Editing

Page text is in `src/build_site.py` (search for the page name, e.g. `PAGES["events.htm"]`). Event details are in the `EVENTS_2025` and `EVENTS_2022` lists near the top; add a new list and section for the next visit. Styles are in `src/site.css`, and every colour and font comes from the tokens in `src/tokens.css`.

Rebuild:

```
pip install pillow
ORIG=/path/to/original/public_html python3 src/build_site.py
```

`ORIG` points at the original site's `public_html/` folder (from `triratnabuddhistcommunityontario.com.zip` or the archive repo), which holds the source photos and PDFs; by default it is `../original/public_html`. The script wipes and rewrites `site/`.

For small text fixes you can also edit the HTML in `site/` directly, but the next rebuild will overwrite it.

## Deploying

- **GitHub Pages (live now):** the `gh-pages` branch holds a copy of `site/` and Pages serves it at https://josephkosofsky.github.io/triratnaontario.org/ until the custom domain is set. To publish changes, rebuild, then copy `site/` to the root of `gh-pages` and push (or switch to a Pages workflow that uploads `site/`). Internal links are relative, so the same files work at that subpath and at the root of triratnaontario.org; canonical and Open Graph URLs already point at https://triratnaontario.org/.

- **Netlify:** connect this repo; `netlify.toml` publishes `site/`. Add the custom domain triratnaontario.org in Netlify. `_redirects` maps old image URLs.
- **Custom domain on GitHub Pages:** add triratnaontario.org under Settings > Pages > Custom domain (with a workflow deploy the `site/CNAME` file alone does not set it).
- **DNS:** point triratnaontario.org at the host (for GitHub Pages: A records 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153, and a `www` CNAME to `<user>.github.io`), then enable HTTPS.
- **Old domain:** have triratnabuddhistcommunityontario.com redirect (301) to https://triratnaontario.org, keeping the path. The page file names are unchanged, so every old page URL works on the new domain.

## Redirect map (old URL to new)

| Old path | New path |
|---|---|
| `/index.html` | `/` (also still served at `/index.html`) |
| `/events.htm` | `/events.htm` |
| `/harshaprabha.htm` | `/harshaprabha.htm` |
| `/news.htm` | `/news.htm` |
| `/media.htm` | `/media.htm` |
| `/links.htm` | `/links.htm` |
| `/retreats.htm` (never existed) | `/events.htm` |
| `/docs/*.pdf`, `/pics/*.pdf` | unchanged |
| `/css/style.css` | `/assets/site.css` |
| `/pics/*.jpg`, `/pics/news/*` | `/news.htm` (images now live in `/assets/img/`) |

## Design

Theme: quiet oat paper, deep green ink, one leaf-green accent; Vollkorn for headings, Hanken Grotesk for text, Newsreader for photo captions. The home page opens on the Buddha image that has travelled to the Ontario events since 2004-05. Built to WCAG AA: semantic landmarks, skip link, visible focus, reduced-motion respected, works without JavaScript.

Checks at handover (local): Lighthouse 98-100 performance, 100 accessibility, 96-100 best practices, 100 SEO on every page; axe 0 violations; 0 broken internal links.

## Binary files

All images, fonts and PDFs are committed: `site/` is complete and can be published as-is. `src/fonts/` and `src/yt/` hold the font files and video thumbnails the generator copies in.
