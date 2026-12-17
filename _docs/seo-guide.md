# SEO guide: giovannipaganistudio.it

This folder starts with `_`, so GitHub Pages does not publish it.

## What the site already has

| Item | Where |
|---|---|
| A real URL for every page (28 pages: home, lists, 23 projects, about, contact) | `/architecture/desert-villa/` etc. |
| Its own title, description and canonical link on each page | `<head>` of each page |
| Social preview (WhatsApp, LinkedIn, Facebook): title, text, photo | `og:` tags |
| Structured data: studio (address, email, founding year), Giovanni Pagani, each project, breadcrumbs | `application/ld+json` in each page |
| Sitemap with every page and all 187 project photos | `/sitemap.xml` |
| robots.txt pointing to the sitemap | `/robots.txt` |
| Descriptive alt text on every photo | project lists and galleries |
| Old `/#architecture/...` links redirect to the new pages | `script.js` |

## 1. Google Search Console (do once)

1. Go to https://search.google.com/search-console and click **Add property**.
2. Choose **Domain** and enter `giovannipaganistudio.it`.
3. Google shows a **TXT record**. Add it in the DNS settings of the company where the domain is registered, then click **Verify**. It can take from a few minutes to a few hours.
   - If DNS access is hard to get: choose **URL prefix** (`https://giovannipaganistudio.it/`) and the **HTML tag** method instead. Send the tag to whoever maintains the site; it goes in `_src/layout.html`, then the site is rebuilt and pushed.
4. Left menu **Sitemaps**: enter `sitemap.xml`, then click **Submit**. Status should become *Success*.
5. Top search bar (**URL inspection**): paste `https://giovannipaganistudio.it/` and click **Request indexing**. Repeat for `/architecture/`, `/design/` and `/about/`.
6. Come back after 1–2 weeks: **Pages** shows what is indexed, and **Enhancements** shows the breadcrumbs found.

To check the structured data of a page: https://search.google.com/test/rich-results

## 2. Bing (also covers DuckDuckGo, Yahoo and ChatGPT search)

https://www.bing.com/webmasters: sign in and choose **Import from Google Search Console**. That's all.

## 3. Google Business Profile (most important for "architect Milan" searches)

https://business.google.com: create the profile for **Giovanni Pagani Studio**, category *Architect* (add *Interior designer*), address **Via San Michele del Carso 11, 20144 Milano**, website `https://giovannipaganistudio.it/`. Write the name and address exactly as on the site. Add 10+ project photos.

## 4. Links from other sites

Google trusts a site more when respected sites link to it:
- Put the website link on Instagram, LinkedIn, Facebook and the DEHUB and GIOPAGANI sites.
- Profiles with project photos and a link: Houzz, Archilovers, Divisare, Architizer.
- Ask magazines or sites that published the projects to link to the project page.

Send the profile URLs to whoever maintains the site so they can be added to the structured data (`sameAs`), which tells Google they belong to the studio.

## 5. The biggest remaining gain: text on project pages

Each project page currently has only a name and photos. Google ranks text, so 2–4 sentences per project would help the most: place, year, type (hotel, villa, retail), scope, materials, and the client where it can be public. An Italian version of the site would also bring Italian searches ("studio di architettura Milano").

## 6. What is in the repository

The GitHub repository is public and shows up in searches, so it only holds what the website needs: the generated pages, the web-sized photos in `assets/img/web/`, and the build scripts and page sources.

These stay on the computer that builds the site and are ignored by git (see `.gitignore`):
- the full-size photo originals (`assets/img/homepage/`, `assets/img/about/`, `DESIGN PER GIO/`)
- the website plan (`.pptx`)
- editor and macOS files (`.idea/`, `.DS_Store`)

`tools/build_images.py` reads the originals, so new photos must be built on a computer that has them.

## Updating the site

- Texts: edit `_src/*.html`, then run `python3 tools/build_site.py`.
- Projects or photos: edit the lists in `tools/build_images.py`, then run `python3 tools/build_images.py`.
- Both rebuild every page, `sitemap.xml` and `robots.txt`. Commit and push all changed files.
- Don't edit the generated `index.html` files directly; the next build overwrites them.
