"""Build the static site into site/dist/ for Cloudflare Pages.

The company homepage is site/dist/index.html. Minerva, the knowledge
standard, is site/dist/minerva/index.html, built from site/template.html.
"""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "site" / "dist"
PAGES = ROOT / "site" / "pages"

NAV = [
    ("home", "Home", "/"),
    ("approach", "Approach", "/approach/"),
    ("minerva", "Minerva", "/minerva/"),
    ("skynet", "Skynet", "/skynet/"),
    ("defence", "Defence", "/defence/"),
    ("blade", "Blade Runner", "/blade-runner/"),
    ("medical", "Medical", "/medical/"),
    ("tech", "Tech", "/tech/"),
    ("chris", "Chris", "/chris-townsend/"),
    ("books", "Books", "/books/"),
    ("contact", "Contact", "/contact/"),
]

DRAWER = [
    ("/", "Home", "Company"),
    ("/approach/", "Approach", "How we work"),
    ("/minerva/", "Minerva", "Truth-seeking and mapping"),
    ("/minerva/standard/", "Standard", "Minerva"),
    ("/minerva/fields/", "Fields", "Minerva"),
    ("/minerva/browser/", "Browser tool", "Minerva"),
    ("/minerva/api/", "API", "Minerva"),
    ("/minerva/mathematics/", "Mathematics", "Minerva"),
    ("/minerva/claimguard/", "ClaimGuard", "Minerva"),
    ("/minerva/evaluation/", "Evaluation", "Minerva"),
    ("/minerva/changelog/", "Changelog", "Minerva"),
    ("/skynet/", "Skynet", "Division"),
    ("/defence/", "Defence", "Division"),
    ("/blade-runner/", "Blade Runner", "Division"),
    ("/medical/", "Medical", "Division"),
    ("/tech/", "Tech", "Division"),
    ("/chris-townsend/", "Chris Townsend", "Founder"),
    ("/chris-townsend/speaking/", "Speaking", "Chris Townsend"),
    ("/chris-townsend/writing/", "Writing", "Chris Townsend"),
    ("/chris-townsend/video/", "Video", "Chris Townsend"),
    ("/chris-townsend/advisory/", "Advisory", "Chris Townsend"),
    ("/books/", "Books", "Economic Warfare series"),
    ("/contact/", "Contact", "Enquiry"),
    ("/privacy/", "Privacy", "Notice"),
    ("/terms/", "Terms", "Notice"),
]

# Former single-page section names, plus the American spelling of Defence.
REDIRECTS = """\
/maths /minerva/#maths 301
/maths/ /minerva/#maths 301
/fields /minerva/#fields 301
/fields/ /minerva/#fields 301
/how /minerva/#how 301
/how/ /minerva/#how 301
/ai /minerva/#ai 301
/ai/ /minerva/#ai 301
/uses /minerva/#uses 301
/uses/ /minerva/#uses 301
/try /minerva/#try 301
/try/ /minerva/#try 301
/api /minerva/#api 301
/api/ /minerva/#api 301
/register /minerva/#contact 301
/register/ /minerva/#contact 301
/defense /defence/ 301
/defense/ /defence/ 301
/about /chris-townsend/ 301
/about/ /chris-townsend/ 301
"""

HASH_REDIRECT = """<script>
(function(){
  var known={home:1,maths:1,fields:1,how:1,ai:1,uses:1,try:1,api:1,about:1,contact:1};
  var h=(location.hash||"").replace(/^#/,"").split("&")[0];
  if(known[h]) location.replace("/minerva/#"+h);
})();
</script>"""

MENU_SCRIPT = """<script>
document.getElementById('menubtn').addEventListener('click',function(){
  var d=document.getElementById('drawer');
  var open=d.hidden;
  d.hidden=!open;
  this.setAttribute('aria-expanded',open?'true':'false');
});
</script>"""


BASE = "https://taxonomy.co.nz"
OG_IMAGE = BASE + "/og-taxonomy.png"
SITEMAP_PAGES = []

META = {
    "index.html": ("Taxonomy: Know What the Evidence Can Actually Support", "Taxonomy is a New Zealand AI company. Minerva labels every claim by owner field, warrant, status and dependencies, so you can see exactly how much weight it will bear."),
    "approach/index.html": ("Our Approach: Owner Field, Warrant, Status and Dependencies | Taxonomy", "How Taxonomy works: every claim gets an owner field, a warrant, a status and its dependencies, so you can state it as strongly as its evidence allows and no stronger."),
    "minerva/index.html": ("Minerva: The Open Knowledge Standard for Claims | Taxonomy", "Minerva gives every claim an owner, a warrant and a dependency trail. 25 fields, 984 stable IDs, a browser tool and an API. Know what the evidence can actually support."),
    "minerva/standard/index.html": ("The Minerva Standard: 25 Fields and 984 Stable IDs | Taxonomy", "The open Minerva standard: 25 fields, 984 stable IDs and defined evidence types, ready to browse, cite and build on."),
    "minerva/browser/index.html": ("Minerva Browser Tool: Search the Fields and Place a Claim | Taxonomy", "Search the 25 Minerva fields and see where a claim sits, with the Minerva browser tool from Taxonomy."),
    "minerva/api/index.html": ("Minerva API: Classify, Place, Audit and Verify Claims | Taxonomy", "The Minerva API exposes classify, place, audit and verify, plus the full field catalog. Every verdict carries its evidence and its reason."),
    "minerva/mathematics/index.html": ("Mathematics: The Reference Domain for Minerva | Taxonomy", "Mathematics is the reference domain for Minerva because it is the field where warrant is clearest. See how Taxonomy tests its methods there first."),
    "minerva/claimguard/index.html": ("ClaimGuard: Check Claims Against the Minerva Standard | Taxonomy", "ClaimGuard checks claims against the Minerva standard. Every verdict carries its evidence and its reason, and where evidence is missing it says unverified. Register your interest."),
    "minerva/evaluation/index.html": ("Evaluation: Minerva's Published Baseline on 203 Claims | Taxonomy", "Taxonomy publishes its own baseline: a frozen test set of 203 claims, scored 62.1% on owner field and 37.9% on warrant. Honest numbers, in the open."),
    "minerva/changelog/index.html": ("Minerva Changelog: Standard Versions and ID Stability | Taxonomy", "Every version of the Minerva standard and the ID stability policy that keeps a tag you set today pointing to the same place next year."),
    "minerva/fields/index.html": ("Minerva Fields: Browse All 25 Fields of Knowledge | Taxonomy", "Browse the 25 fields of the Minerva catalog. Each field page lists its key line and links to the full pyramid JSON."),
    "skynet/index.html": ("Skynet: Satellite and Imagery Intelligence | Taxonomy", "Skynet is the Taxonomy division for satellite and imagery intelligence, home of Mountain Maps, a 3D field guide to New Zealand."),
    "defence/index.html": ("Defence: Know What an Assessment Rests On | Taxonomy", "Taxonomy Defence shows which parts of an assessment rest on evidence and which rest on assumption, so every decision stands on what the evidence can support."),
    "blade-runner/index.html": ("Blade Runner: AI-Agent Security Research | Taxonomy", "Blade Runner is Taxonomy's security research for AI agents: see what an agent can reach, what it can do and where it can be turned against you."),
    "medical/index.html": ("Medical: See the Evidence Grade Behind a Clinical Claim | Taxonomy", "Taxonomy Medical shows you the evidence grade behind a clinical claim before it reaches a decision."),
    "tech/index.html": ("Tech: AI Architecture Built to Say What It Knows | Taxonomy", "Taxonomy Tech builds engineering and AI architecture that says what it knows, and no more."),
    "chris-townsend/index.html": ("Chris Townsend: Founder of Taxonomy, AI Architect and Author", "Chris Townsend is the founder and CEO of Taxonomy, an AI architect in New Zealand, a former 1RNZIR intelligence analyst and the author of the Economic Warfare book series."),
    "chris-townsend/speaking/index.html": ("Speaking: Book Chris Townsend for Keynotes and Workshops", "Keynotes and workshops from Chris Townsend on AI, evidence and knowing what you know, from a speaker who has presented to senior US defence and intelligence personnel."),
    "chris-townsend/writing/index.html": ("Writing: Sentinel Geopolitical and the Economic Warfare Books", "Essays, free lecture series and the Economic Warfare books by Chris Townsend: defence logistics, offensive realism and the philosophy of butter, with the working shown."),
    "chris-townsend/video/index.html": ("Video: Lectures and Talks by Chris Townsend", "Watch Chris Townsend's free lecture series on defence logistics, economic warfare and trade on Sentinel Geopolitical, plus plain-English readings of Advaita Vedanta."),
    "chris-townsend/advisory/index.html": ("Advisory: AI Architecture and Evidence-Aware Systems | Chris Townsend", "Hands-on advisory from Chris Townsend on AI architecture and evidence-aware systems that say what they know, and no more."),
    "books/index.html": ("Books: The Economic Warfare Series by Chris Townsend", "The Economic Warfare series by Chris Townsend: three Advanced Editions on defence logistics, offensive realism and how trade really works. On Kindle and paperback at Amazon."),
    "contact/index.html": ("Contact Taxonomy: Speaking, Advisory, Press and Divisions", "Get in touch with Taxonomy about a division, a talk, an advisory question or a press enquiry. You will get a reply from a person, not a bot."),
    "privacy/index.html": ("Privacy Notice | Taxonomy", "The Taxonomy privacy notice."),
    "terms/index.html": ("Terms of Use | Taxonomy", "The Taxonomy terms of use."),
}

BOOKS_OG = BASE + "/og-books.jpg"


def canonical_path(rel):
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return None


def seo_inject(rel, html):
    """Apply the title and description overrides, then add canonical and Open Graph tags."""
    title_desc = META.get(rel)
    if title_desc:
        title, desc = title_desc
        html, n = re.subn(r"<title>.*?</title>", lambda m: "<title>" + esc(title) + "</title>", html, count=1, flags=re.S)
        assert n == 1, rel
        html, n = re.subn(r'<meta name="description" content="[^"]*">', lambda m: '<meta name="description" content="' + esc(desc) + '">', html, count=1)
        assert n == 1, rel
    path = canonical_path(rel)
    if path is None:
        tags = '<meta name="robots" content="noindex">'
    else:
        title = re.search(r"<title>(.*?)</title>", html, re.S).group(1)
        desc = re.search(r'<meta name="description" content="([^"]*)">', html).group(1)
        url = BASE + path
        image = BOOKS_OG if rel == "books/index.html" else OG_IMAGE
        tags = "\n".join([
            f'<link rel="canonical" href="{url}">',
            '<meta property="og:site_name" content="Taxonomy">',
            '<meta property="og:locale" content="en_NZ">',
            '<meta property="og:type" content="website">',
            f'<meta property="og:title" content="{title}">',
            f'<meta property="og:description" content="{desc}">',
            f'<meta property="og:url" content="{url}">',
            f'<meta property="og:image" content="{image}">',
            '<meta name="twitter:card" content="summary_large_image">',
            f'<meta name="twitter:title" content="{title}">',
            f'<meta name="twitter:description" content="{desc}">',
            f'<meta name="twitter:image" content="{image}">',
        ])
        if rel not in SITEMAP_PAGES:
            SITEMAP_PAGES.append(rel)
    if "</head>" in html:
        return html.replace("</head>", tags + "\n</head>", 1)
    # The Minerva template has no explicit head end tag. Its head metadata ends at the style block.
    assert "</style>" in html, rel
    return html.replace("</style>", "</style>\n" + tags, 1)


def write_seo_files():
    urls = []
    for rel in sorted(SITEMAP_PAGES, key=lambda r: canonical_path(r)):
        urls.append(f"  <url><loc>{BASE}{canonical_path(rel)}</loc></url>")
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n"
    (DIST / "sitemap.xml").write_text(sm, encoding="utf-8")
    # Keep Cloudflare's content-signal notice, which it served here before this file existed.
    header = (ROOT / "site" / "robots-header.txt").read_text(encoding="utf-8").rstrip("\n")
    (DIST / "robots.txt").write_text(f"{header}\n\nUser-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    assets = ROOT / "site" / "assets"
    for src in sorted(assets.glob("*")):
        target = DIST / ("books" if src.name.startswith("cover-") else ".") / src.name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, target)
    print(f"sitemap.xml written, {len(urls)} URLs; robots.txt written")



def page_rules():
    src = (ROOT / "engine" / "rules.mjs").read_text(encoding="utf-8")
    if "/*__RULES_JS__*/" in src:
        raise SystemExit("rules file must not contain the page marker")
    return re.sub(r"^export ", "", src, flags=re.M)


def patch_minerva_nav(t):
    """Add the Books page to the Minerva page's own tab bar, drawer and footer."""
    for old, new in [
        ('<a class="tab" href="/chris-townsend/">Chris</a><a class="tab" href="/contact/">Contact</a>',
         '<a class="tab" href="/chris-townsend/">Chris</a><a class="tab" href="/books/">Books</a><a class="tab" href="/contact/">Contact</a>'),
        ("['/chris-townsend/advisory/','Advisory','Chris Townsend'],", "['/chris-townsend/advisory/','Advisory','Chris Townsend'],['/books/','Books','Economic Warfare series'],"),
        ('<a href="/chris-townsend/">Chris Townsend</a><a href="/contact/">Contact</a><a href="/privacy/">Privacy</a>',
         '<a href="/chris-townsend/">Chris Townsend</a><a href="/books/">Books</a><a href="/contact/">Contact</a><a href="/privacy/">Privacy</a>'),
    ]:
        assert old in t, old[:60]
        t = t.replace(old, new, 1)
    return t


def build_minerva():
    t = (ROOT / "site" / "template.html").read_text(encoding="utf-8")
    if "/*__RULES_JS__*/" not in t:
        raise SystemExit("rules marker missing from site/template.html")
    data = json.loads((ROOT / "site" / "site_data.json").read_text(encoding="utf-8"))
    lex = json.loads((ROOT / "engine" / "lexicon.json").read_text(encoding="utf-8"))
    cb = (ROOT / "pilot" / "codebook.md").read_text(encoding="utf-8")
    t = t.replace("/*__RULES_JS__*/", page_rules())
    t = (
        t.replace("__LEX__", json.dumps(lex, ensure_ascii=False))
        .replace("__CODEBOOK__", json.dumps(cb, ensure_ascii=False))
        .replace("__DATA__", json.dumps(data, ensure_ascii=False))
    )
    t = re.sub(r"[Tt]he Taxonomy", "Taxonomy", t)
    t = patch_minerva_nav(t)
    t = seo_inject("minerva/index.html", t)
    out = DIST / "minerva" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(t, encoding="utf-8")
    print(f"site/dist/minerva/index.html written, {len(t)} bytes")
    return t


def style_block():
    raw = (ROOT / "site" / "template.html").read_text(encoding="utf-8")
    match = re.search(r"<style>.*?</style>", raw, re.S)
    if not match:
        raise SystemExit("style block missing from site/template.html")
    return match.group(0)


def render_page(title, description, active, crumb_tail, body, hash_redirect=False):
    tabs = []
    for key, label, href in NAV:
        current = ' aria-current="page"' if key == active else ""
        tabs.append(f'<a class="tab" href="{href}"{current}>{label}</a>')
    drawer = "".join(
        f'<a href="{href}">{label}<small>{desc}</small></a>' for href, label, desc in DRAWER
    )
    crumb = 'You are here: <a href="/">Home</a>'
    if crumb_tail:
        crumb += " &gt; " + crumb_tail
    redirect = HASH_REDIRECT if hash_redirect else ""
    return f"""<!DOCTYPE html>
<html lang="en-NZ">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{description}">
<title>{title}</title>
{style_block()}
{redirect}
</head>
<body>
<div class="page">
<div class="util"><span>Taxonomy · New Zealand</span><span><a href="/minerva/">Minerva</a></span><span><a href="/chris-townsend/">Chris Townsend</a></span><span><a href="/contact/">Contact</a></span></div>
<div class="banner">
  <button class="menubtn" id="menubtn" type="button" aria-expanded="false" aria-controls="drawer"><span class="bars" aria-hidden="true"><i></i><i></i><i></i></span>Menu</button>
  <svg class="seal" viewBox="0 0 60 60" aria-hidden="true"><circle cx="30" cy="30" r="28" fill="#173a6b" stroke="#c9a227" stroke-width="3"/><circle cx="30" cy="30" r="22" fill="none" stroke="#c9a227" stroke-width="1"/><polygon points="30,13 45,42 15,42" fill="#c9a227"/><line x1="20.5" y1="31" x2="39.5" y2="31" stroke="#173a6b" stroke-width="1.6"/><line x1="25.5" y1="22" x2="34.5" y2="22" stroke="#173a6b" stroke-width="1.6"/></svg>
  <a class="brand" href="/"><b>Taxonomy</b><span>An AI company · New Zealand</span></a>
  <form class="search" role="search" action="/minerva/" method="get"><label for="q" style="position:absolute;left:-9999px">Search a field</label><input id="q" name="q" placeholder="Search a field, e.g. Law"><button type="submit">Go</button></form>
</div>
<nav class="drawer" id="drawer" hidden aria-label="Site menu">{drawer}</nav>
<nav class="tabs" aria-label="Taxonomy">{''.join(tabs)}</nav>
<div class="crumb">{crumb}</div>
<div class="body">
{body}
</div>
<footer>
  <div class="fcols">
    <div><b>Taxonomy</b><a href="/">Home</a><a href="/approach/">Approach</a><a href="/chris-townsend/">About Chris</a><a href="/books/">Books</a><a href="/contact/">Contact</a><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a></div>
    <div><b>Divisions</b><a href="/minerva/">Minerva</a><a href="/skynet/">Skynet</a><a href="/defence/">Defence</a><a href="/blade-runner/">Blade Runner</a><a href="/medical/">Medical</a><a href="/tech/">Tech</a></div>
    <div><b>Minerva</b><a href="/minerva/standard/">Standard</a><a href="/minerva/fields/">Fields</a><a href="/minerva/browser/">Browser tool</a><a href="/minerva/api/">API</a><a href="/minerva/mathematics/">Mathematics</a><a href="/minerva/claimguard/">ClaimGuard</a><a href="/minerva/evaluation/">Evaluation</a><a href="/minerva/changelog/">Changelog</a></div>
    <div><b>Chris Townsend</b><a href="/chris-townsend/speaking/">Speaking</a><a href="/chris-townsend/writing/">Writing</a><a href="/chris-townsend/video/">Video</a><a href="/chris-townsend/advisory/">Advisory</a><a href="/books/">Books</a></div>
  </div>
  <p>Taxonomy · New Zealand<br>
  <a href="/minerva/">Minerva</a> · <a href="/skynet/">Skynet</a> · <a href="/defence/">Defence</a> · <a href="/blade-runner/">Blade Runner</a> · <a href="/medical/">Medical</a> · <a href="/tech/">Tech</a> · <a href="/chris-townsend/">About Chris</a> · <a href="/books/">Books</a> · <a href="/contact/">Contact</a> · <a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a><br>
  <em>Know what the evidence can actually support.</em></p>
</footer>
</div>
{MENU_SCRIPT}
</body>
</html>
"""


def esc(text):
    return (str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


def build_fields():
    catalog = json.loads((ROOT / "engine" / "minerva_catalog.json").read_text(encoding="utf-8"))
    data_dir = DIST / "minerva" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    for src in sorted((ROOT / "pyramids").glob("*.json")):
        shutil.copyfile(src, data_dir / src.name)
    items = []
    for field in catalog["fields"]:
        code = field["code"]
        holds = "holds" if field.get("holds") is True else ("legacy format" if field.get("holds") is None else "does not hold")
        misplaced = field.get("misplaced")
        extra = f" Misplaced items: {misplaced}." if isinstance(misplaced, int) else ""
        items.append(
            f'<li><a href="/minerva/fields/{code}/">{esc(code)} — {esc(field["name"])}</a>. {holds}.{extra}</li>'
        )
        sections = []
        for section in field.get("sections") or []:
            blob = " ".join([section.get("id") or "", section.get("statement") or "", " ".join(section.get("keywords") or [])]).lower()
            sections.append(
                f'<section data-sec="{esc(blob)}"><h2>{esc(section.get("id"))}</h2><p>{esc(section.get("statement"))}</p></section>'
            )
        body = f"""<aside class="side">
  <div class="box"><h4>Minerva</h4><div class="in"><ul>
    <li><a href="/minerva/fields/">All fields</a></li>
    <li><a href="/minerva/standard/">Standard</a></li>
  </ul></div></div>
</aside>
<main>
  <h1>{esc(field["name"])}</h1>
  <p class="lead">{esc(field.get("governing_thought") or "")}</p>
  <p>Catalog depth is the key line and the section under it. The full pyramid JSON is <a href="/minerva/data/{code}.json">{code}.json</a>. This page does not fetch it.</p>
  <p><label for="filter">Filter sections</label> <input id="filter" type="search" autocomplete="off"></p>
  {''.join(sections)}
</main>
<script>
document.getElementById("filter").addEventListener("input", function () {{
  var q = this.value.toLowerCase();
  var nodes = document.querySelectorAll("[data-sec]");
  for (var i = 0; i < nodes.length; i++) {{
    nodes[i].hidden = q && nodes[i].getAttribute("data-sec").indexOf(q) === -1;
  }}
}});
</script>"""
        write_page(
            f"minerva/fields/{code}/index.html",
            render_page(f"{code} · Fields · Minerva", f"{field['name']} in the Minerva catalog.", "minerva",
                        f'<a href="/minerva/">Minerva</a> &gt; <a href="/minerva/fields/">Fields</a> &gt; {code}', body),
        )
    index_body = f"""<aside class="side">
  <div class="box"><h4>Minerva</h4><div class="in"><ul>
    <li><a href="/minerva/standard/">Standard</a></li>
    <li><a href="/minerva/api/">API</a></li>
  </ul></div></div>
</aside>
<main>
  <h1>Fields</h1>
  <p class="lead">Twenty-five fields, from the catalog built with the site. Each page lists the key line. The full JSON sits beside it.</p>
  <ul>
    {''.join(items)}
  </ul>
</main>"""
    write_page(
        "minerva/fields/index.html",
        render_page("Fields · Minerva", "Browse the 25 Minerva fields.", "minerva",
                    '<a href="/minerva/">Minerva</a> &gt; Fields', index_body),
    )


def write_page(rel, html):
    html = seo_inject(rel, html)
    out = DIST / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"site/dist/{rel} written, {len(html)} bytes")


def main():
    build_minerva()
    pages = [
        ("index.html", "home.html", "Taxonomy", "Know what the evidence can actually support.", "home", "", True),
        ("approach/index.html", "approach.html", "Approach · Taxonomy", "How Taxonomy works: owner field, warrant, status and dependencies.", "approach", "Approach", False),
        ("minerva/standard/index.html", "minerva-standard.html", "The standard · Minerva", "The open standard: 25 fields and 984 stable IDs.", "minerva", '<a href="/minerva/">Minerva</a> &gt; Standard', False),
        ("minerva/browser/index.html", "minerva-browser.html", "Browser tool · Minerva", "The Minerva browser tool.", "minerva", '<a href="/minerva/">Minerva</a> &gt; Browser tool', False),
        ("minerva/api/index.html", "minerva-api.html", "API · Minerva", "API design for the Minerva standard.", "minerva", '<a href="/minerva/">Minerva</a> &gt; API', False),
        ("minerva/mathematics/index.html", "minerva-mathematics.html", "Mathematics · Minerva", "Mathematics, the reference domain.", "minerva", '<a href="/minerva/">Minerva</a> &gt; Mathematics', False),
        ("minerva/claimguard/index.html", "minerva-claimguard.html", "ClaimGuard · Minerva", "ClaimGuard is in development.", "minerva", '<a href="/minerva/">Minerva</a> &gt; ClaimGuard', False),
        ("minerva/evaluation/index.html", "minerva-evaluation.html", "Evaluation · Minerva", "Baseline scores on a frozen test set of 203 claims.", "minerva", '<a href="/minerva/">Minerva</a> &gt; Evaluation', False),
        ("minerva/changelog/index.html", "minerva-changelog.html", "Changelog · Minerva", "Standard versions and the ID stability policy.", "minerva", '<a href="/minerva/">Minerva</a> &gt; Changelog', False),
        ("skynet/index.html", "skynet.html", "Skynet · Taxonomy", "Skynet is a division of Taxonomy.", "skynet", "Skynet", False),
        ("defence/index.html", "defence.html", "Defence · Taxonomy", "Defence is a division of Taxonomy.", "defence", "Defence", False),
        ("blade-runner/index.html", "blade.html", "Blade Runner · Taxonomy", "Blade Runner is a division of Taxonomy.", "blade", "Blade Runner", False),
        ("medical/index.html", "medical.html", "Medical · Taxonomy", "Medical is a division of Taxonomy.", "medical", "Medical", False),
        ("tech/index.html", "tech.html", "Tech · Taxonomy", "Tech is a division of Taxonomy.", "tech", "Tech", False),
        ("chris-townsend/index.html", "chris.html", "Chris Townsend · Taxonomy", "Chris Townsend, founder and CEO of Taxonomy.", "chris", "Chris Townsend", False),
        ("chris-townsend/speaking/index.html", "chris-speaking.html", "Speaking · Chris Townsend", "Speaking.", "chris", '<a href="/chris-townsend/">Chris Townsend</a> &gt; Speaking', False),
        ("chris-townsend/writing/index.html", "chris-writing.html", "Writing · Chris Townsend", "Writing.", "chris", '<a href="/chris-townsend/">Chris Townsend</a> &gt; Writing', False),
        ("chris-townsend/video/index.html", "chris-video.html", "Video · Chris Townsend", "Video.", "chris", '<a href="/chris-townsend/">Chris Townsend</a> &gt; Video', False),
        ("chris-townsend/advisory/index.html", "chris-advisory.html", "Advisory · Chris Townsend", "Advisory.", "chris", '<a href="/chris-townsend/">Chris Townsend</a> &gt; Advisory', False),
        ("books/index.html", "books.html", "Books · Chris Townsend", "The Economic Warfare series.", "books", "Books", False),
        ("contact/index.html", "contact.html", "Contact · Taxonomy", "Contact Taxonomy.", "contact", "Contact", False),
        ("privacy/index.html", "privacy.html", "Privacy · Taxonomy", "Privacy.", "privacy", "Privacy", False),
        ("terms/index.html", "terms.html", "Terms · Taxonomy", "Terms.", "terms", "Terms", False),
        ("404.html", "404.html", "Page not found · Taxonomy", "That address is not on this site.", "", "Page not found", False),
    ]
    for rel, src, title, description, active, crumb, redirect in pages:
        body = (PAGES / src).read_text(encoding="utf-8").strip()
        if rel.startswith("minerva/") and 'href="/minerva/standard/"' in body:
            body = body.replace(
                '<li><a href="/minerva/standard/">Standard</a></li>',
                '<li><a href="/minerva/standard/">Standard</a></li>\n    <li><a href="/minerva/fields/">Fields</a></li>',
                1,
            )
        write_page(rel, render_page(title, description, active, crumb, body, redirect))
    build_fields()
    about = DIST / "about"
    if about.exists():
        shutil.rmtree(about)
        print("removed site/dist/about (redirects to /chris-townsend/)")
    (DIST / "_redirects").write_text(REDIRECTS, encoding="utf-8")
    write_seo_files()
    print("site/dist/_redirects written")


if __name__ == "__main__":
    main()
