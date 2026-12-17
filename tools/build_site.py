#!/usr/bin/env python3
"""Generate every page of the site, plus sitemap.xml and robots.txt.

Each page gets its own URL, title, description, social-preview tags and
structured data, so search engines can index it.

    python3 tools/build_site.py

Edit the sources, then re-run:
    _src/layout.html            page frame (head, sidebar, scripts)
    _src/architecture-intro.html, _src/design-intro.html, _src/about.html,
    _src/contact.html, _src/notfound.html
    _src/data.json              projects and their photos (written by
                                tools/build_images.py, which also runs this script)
Never edit the generated index.html files directly: they are overwritten.
"""
import html
import json
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_src"
SITE = "https://giovannipaganistudio.it"
STUDIO = "Giovanni Pagani Studio"

SECTIONS = {
    "architecture": {
        "label": "Architecture",
        "title": f"Architecture | {STUDIO}",
        "description": "Architecture and interiors by Giovanni Pagani Studio: villas, hotels, "
                       "penthouses and retail projects in Italy and abroad, from Porto Cervo "
                       "to San Francisco.",
        "kind": "an architecture project",
    },
    "design": {
        "label": "Design",
        "title": f"Design | {STUDIO}",
        "description": "Furniture and lighting designed by Giovanni Pagani: sofas, dining "
                       "tables, a bench, a bed and floor lamps with a refined, eclectic character.",
        "kind": "a design",
    },
}

SMALL_WORDS = {"in", "the", "of", "and", "a"}


def nice(name):
    """'LIVING IN THE PAST floor lamp' -> 'Living in the Past Floor Lamp'."""
    out = []
    for i, w in enumerate(name.split()):
        if any(c.isdigit() for c in w):
            out.append(w.upper())
        elif i and w.lower() in SMALL_WORDS:
            out.append(w.lower())
        else:
            out.append(w.capitalize() if "'" not in w else w.title())
    return " ".join(out)


def esc(s):
    return html.escape(s, quote=True)


def read(name):
    return (SRC / name).read_text(encoding="utf-8")


# ---------- structured data ----------
STUDIO_LD = {
    "@type": "ProfessionalService",
    "@id": f"{SITE}/#studio",
    "name": STUDIO,
    "description": "Architecture, interior design and furniture design studio founded in 1996.",
    "url": f"{SITE}/",
    "logo": f"{SITE}/apple-touch-icon.png",
    "image": f"{SITE}/assets/img/web/architecture/private-villa/01.jpg",
    "email": "info@giovannipaganistudio.it",
    "foundingDate": "1996",
    "address": {
        "@type": "PostalAddress",
        "streetAddress": "Via San Michele del Carso 11",
        "postalCode": "20144",
        "addressLocality": "Milano",
        "addressRegion": "MI",
        "addressCountry": "IT",
    },
    "founder": {"@id": f"{SITE}/#giovanni-pagani"},
}
PERSON_LD = {
    "@type": "Person",
    "@id": f"{SITE}/#giovanni-pagani",
    "name": "Giovanni Pagani",
    "jobTitle": "Architect and designer",
    "image": f"{SITE}/assets/img/web/about/giovanni.jpg",
    "url": f"{SITE}/about/",
    "worksFor": {"@id": f"{SITE}/#studio"},
}
WEBSITE_LD = {
    "@type": "WebSite",
    "@id": f"{SITE}/#website",
    "url": f"{SITE}/",
    "name": STUDIO,
    "publisher": {"@id": f"{SITE}/#studio"},
    "inLanguage": "en",
}


def breadcrumbs(*items):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": u}
            for i, (n, u) in enumerate(items, 1)
        ],
    }


def jsonld(*nodes):
    return json.dumps({"@context": "https://schema.org", "@graph": list(nodes)},
                      indent=2, ensure_ascii=False).replace("</", "<\\/")


# ---------- page pieces ----------
def menu(active):
    lines = []
    for key, label in [("architecture", "Architecture"), ("design", "Design"),
                       ("about", "About"), ("contact", "Contact")]:
        cls = "menu-btn active" if key == active else "menu-btn"
        cur = ' aria-current="page"' if key == active else ""
        lines.append(f'    <a href="/{key}/" class="{cls}"{cur}>{label}</a>')
    return "\n".join(lines)


def list_view(section, projects):
    intro = read(f"{section}-intro.html").strip()
    cards = []
    for i, p in enumerate(projects):
        title = nice(p["name"])
        load = "eager" if i < 2 else "lazy"
        cards.append(
            f'      <a class="project-card" href="/{section}/{p["slug"]}/">'
            f'<span class="project-label">{esc(p["name"])}</span>'
            f'<img src="{p["images"][0]}" alt="{esc(title)} by Giovanni Pagani" '
            f'loading="{load}" decoding="async"></a>')
    return (f'  <section class="view active">\n'
            f'    <header class="section-header"><h1>{section.upper()}</h1></header>\n'
            f'    {intro}\n'
            f'    <div class="project-list">\n' + "\n".join(cards) + "\n    </div>\n"
            f'  </section>')


def detail_view(section, p):
    title = nice(p["name"])
    alt = f"{title}, {SECTIONS[section]['kind']} by Giovanni Pagani Studio"
    images = json.dumps(p["images"])
    n = len(p["images"])
    count = f"01 / {n:02d}" if n > 1 else ""
    hidden = " hidden" if n < 2 else ""
    return f'''  <section class="view active detail">
    <header class="section-header"><a class="section-link" href="/{section}/">{section.upper()}</a></header>
    <div class="detail-stage" data-images='{esc(images)}' data-alt="{esc(alt)}" data-back="/{section}/">
      <button class="nav-arrow prev" type="button" aria-label="Previous image"{hidden}></button>
      <div class="detail-image">
        <img src="{p["images"][0]}" alt="{esc(alt)}, image 1 of {n}" fetchpriority="high">
      </div>
      <button class="nav-arrow next" type="button" aria-label="Next image"{hidden}></button>
    </div>
    <div class="name-bar">
      <h1 class="detail-name">{esc(p["name"])}</h1>
      <span class="detail-count" aria-live="polite">{count}</span>
    </div>
  </section>'''


LANDING = '''  <section class="view active landing">
    <h1 class="visually-hidden">Giovanni Pagani Studio: architecture and design, Milano</h1>
    <div class="landing-image">
      <img src="/assets/img/web/architecture/private-villa/01.jpg" alt="Private villa by Giovanni Pagani Studio, architectural model" fetchpriority="high">
    </div>
  </section>'''


# ---------- build ----------
def main():
    data = json.loads((SRC / "data.json").read_text(encoding="utf-8"))
    layout = read("layout.html")
    pages = []        # (path, url, images) for the sitemap

    def write(path, *, title, description, content, active="", image=None,
              og_type="website", ld=(), robots="index, follow, max-image-preview:large",
              sitemap_images=()):
        url = SITE + ("/" + path if path else "/")
        out = layout
        for key, val in {
            "title": esc(title), "description": esc(description), "robots": robots,
            "url": url, "og_type": og_type,
            "image": SITE + (image or "/assets/img/web/architecture/private-villa/01.jpg"),
            "jsonld": jsonld(STUDIO_LD, WEBSITE_LD, *ld),
            "menu": menu(active), "content": content,
        }.items():
            out = out.replace("{{" + key + "}}", val)
        if robots == "noindex":
            out = out.replace(f'<link rel="canonical" href="{url}">\n', "")
        target = ROOT / path / "index.html" if not path.endswith(".html") else ROOT / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(out, encoding="utf-8")
        if robots.startswith("index"):
            pages.append((url, sitemap_images))

    home = ("Home", f"{SITE}/")
    # home
    write("", title=f"{STUDIO} | Architecture and Design, Milano",
          description="Giovanni Pagani Studio: architecture, interiors and furniture design in "
                      "Milan since 1996. Hotels, villas, retail and residential projects in "
                      "Italy and abroad.",
          content=LANDING, ld=(PERSON_LD,),
          sitemap_images=["/assets/img/web/architecture/private-villa/01.jpg"])

    # lists + project pages
    for section, meta in SECTIONS.items():
        projects = data[section]
        crumb = (meta["label"], f"{SITE}/{section}/")
        write(f"{section}/", title=meta["title"], description=meta["description"],
              content=list_view(section, projects), active=section,
              image=projects[0]["images"][0],
              ld=({"@type": "CollectionPage", "name": meta["title"], "url": crumb[1],
                   "isPartOf": {"@id": f"{SITE}/#website"},
                   "hasPart": [{"@type": "CreativeWork", "name": nice(p["name"]),
                                "url": f"{SITE}/{section}/{p['slug']}/"} for p in projects]},
                  breadcrumbs(home, crumb)),
              sitemap_images=[p["images"][0] for p in projects])
        for p in projects:
            title = nice(p["name"])
            url = f"{SITE}/{section}/{p['slug']}/"
            if section == "architecture":
                desc = (f"{title}: architecture and interior design by Giovanni Pagani Studio, "
                        f"Milano. Photo gallery of the project, {len(p['images'])} images.")
            else:
                desc = (f"{title} designed by Giovanni Pagani, part of the studio's furniture and "
                        f"lighting collection. Photo gallery, {len(p['images'])} images.")
            write(f"{section}/{p['slug']}/", title=f"{title} | {meta['label']} | {STUDIO}",
                  description=desc, content=detail_view(section, p), active=section,
                  image=p["images"][0], og_type="article",
                  ld=({"@type": "CreativeWork", "@id": url + "#work", "name": title,
                       "url": url, "genre": meta["label"],
                       "image": [SITE + i for i in p["images"]],
                       "creator": {"@id": f"{SITE}/#giovanni-pagani"},
                       "publisher": {"@id": f"{SITE}/#studio"}},
                      breadcrumbs(home, crumb, (title, url))),
                  sitemap_images=p["images"])

    write("about/", title=f"About Giovanni Pagani | {STUDIO}",
          description="Giovanni Pagani founded his studio in 1996 in Parma. Architect and "
                      "designer, founder of the GIOPAGANI brand and co-founder of DEHUB.",
          content=read("about.html").rstrip(), active="about", og_type="profile",
          image="/assets/img/web/about/giovanni.jpg",
          ld=({**PERSON_LD, "description": "Architect and designer. Founded his studio in 1996 "
               "in Parma, the GIOPAGANI brand in 2015 and the GIOPAGANI Atelier in Milan in 2016.",
               "brand": {"@type": "Brand", "name": "GIOPAGANI"}},
              {"@type": "ProfilePage", "url": f"{SITE}/about/",
               "mainEntity": {"@id": f"{SITE}/#giovanni-pagani"}},
              breadcrumbs(home, ("About", f"{SITE}/about/"))),
          sitemap_images=["/assets/img/web/about/giovanni.jpg"])

    write("contact/", title=f"Contact | {STUDIO}",
          description="Contact Giovanni Pagani Studio: Via San Michele del Carso 11, "
                      "20144 Milano, Italy. info@giovannipaganistudio.it",
          content=read("contact.html").rstrip(), active="contact",
          ld=({"@type": "ContactPage", "url": f"{SITE}/contact/",
               "about": {"@id": f"{SITE}/#studio"}},
              breadcrumbs(home, ("Contact", f"{SITE}/contact/"))))

    write("404.html", title=f"Page not found | {STUDIO}",
          description="This page does not exist.", content=read("notfound.html").rstrip(),
          robots="noindex")

    # sitemap with image entries
    today = date.today().isoformat()
    rows = []
    for url, imgs in pages:
        img_xml = "".join(f"\n    <image:image><image:loc>{SITE}{i}</image:loc></image:image>"
                          for i in imgs)
        rows.append(f"  <url>\n    <loc>{url}</loc>\n    <lastmod>{today}</lastmod>{img_xml}\n  </url>")
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
        '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
        + "\n".join(rows) + "\n</urlset>\n", encoding="utf-8")

    shutil.copyfile(SRC / "robots.txt", ROOT / "robots.txt")
    print(f"wrote {len(pages)} indexable pages, 404.html, sitemap.xml, robots.txt")


if __name__ == "__main__":
    main()
