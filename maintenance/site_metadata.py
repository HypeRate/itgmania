"""Generate public discovery files from visible FAQs and verified product facts.

Run with --check in CI to reject stale JSON-LD, feeds and AI summaries.
No network access or current-time stamping is used.
"""
import argparse
from datetime import datetime
from email.utils import format_datetime
from html import escape, unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"


class PlainText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in ("br", "p", "li", "h1", "h2", "h3", "tr", "td", "th"):
            self.parts.append(" ")

    def handle_endtag(self, tag):
        self.parts.append(" ")

    def handle_data(self, data):
        self.parts.append(data)


def plain(fragment):
    parser = PlainText()
    parser.feed(fragment)
    return " ".join("".join(parser.parts).split())


def dump(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def inject_schema(html, graph):
    script = dump({"@context": "https://schema.org", "@graph": graph}).replace("<", "\\u003c")
    block = ('<!-- structured-data:start -->\n'
             '  <script type="application/ld+json" id="site-structured-data">\n'
             + script + '  </script>\n  <!-- structured-data:end -->')
    output, count = re.subn(r"<!-- structured-data:start -->.*?<!-- structured-data:end -->",
                            lambda _: block, html, flags=re.S)
    if count != 1:
        raise ValueError("Exactly one structured-data marker pair is required per page.")
    return output


def make_files():
    data = json.loads((SITE / "content.json").read_text(encoding="utf-8"))
    release = json.loads((SITE / "release.json").read_text(encoding="utf-8"))
    if data["latestRelease"]["tag"] != release["tag"]:
        raise ValueError("Update verified release facts in content.json to match release.json.")
    base = data["url"]
    pub = data["publisher"]
    org_id = pub["url"] + "#organization"
    website_id, app_id = base + "#website", base + "#software"
    html = (SITE / "index.html").read_text(encoding="utf-8")
    about = (SITE / "about/index.html").read_text(encoding="utf-8")
    title = unescape(re.search(r"<title>(.*?)</title>", html, re.S)[1])
    if title != data["title"] or not plain(re.search(r"<h1>(.*?)</h1>", html, re.S)[1]).startswith(data["name"]):
        raise ValueError("Visible title and H1 must identify the verified product name.")
    if f'datetime="{data["lastReviewed"]}"' not in about:
        raise ValueError("Visible about-page review date must match content.json.")
    if data["latestRelease"]["tag"] not in plain(about):
        raise ValueError("The about page must identify the current release.")

    # Derive every FAQ representation from the crawlable, visible HTML answers.
    section = html.split('<div class="faq-list">', 1)[1].split('</div></div></section>', 1)[0]
    questions = []
    for match in re.finditer(r"<details([^>]*)>(.*?)</details>", section, re.S):
        attributes, inner = match.groups()
        question = plain(re.search(r"<summary>(.*?)</summary>", inner, re.S)[1])
        answer = plain(re.search(r"</summary>(.*)", inner, re.S)[1])
        existing_id = re.search(r'\bid="([^"]+)"', attributes)
        slug = "faq-" + re.sub(r"[^a-z0-9]+", "-", question.lower()).strip("-")
        identifier = existing_id[1] if existing_id else slug
        if not existing_id:
            html = html.replace(match[0], f'<details id="{identifier}"{attributes}>{inner}</details>', 1)
        questions.append({"@type": "Question", "@id": base + "#" + identifier,
                          "name": question, "acceptedAnswer": {"@type": "Answer", "text": answer}})
    if len(questions) < 7 or len({q["@id"] for q in questions}) != len(questions):
        raise ValueError("Expected distinct visible addon FAQs.")

    organization = {"@type": "Organization", "@id": org_id, "name": pub["name"],
                    "url": pub["url"], "email": pub["email"],
                    "logo": {"@type": "ImageObject", "url": pub["logo"], "width": 256, "height": 256},
                    "sameAs": pub["sameAs"],
                    "contactPoint": {"@type": "ContactPoint", "contactType": "general enquiries",
                                     "email": pub["email"], "url": base + "about/#contact"}}
    website = {"@type": "WebSite", "@id": website_id, "name": data["name"], "url": base,
               "description": data["description"], "inLanguage": "en", "publisher": {"@id": org_id},
               "potentialAction": {"@type": "SearchAction", "target": {
                   "@type": "EntryPoint", "urlTemplate": base + "?q={search_term_string}#faq"},
                   "query-input": "required name=search_term_string"}}
    release_url = "https://github.com/HypeRate/itgmania/releases/tag/" + release["tag"]
    software = {"@type": "SoftwareApplication", "@id": app_id, "name": data["name"], "url": base,
                "description": data["description"], "applicationCategory": "GameApplication",
                "applicationSubCategory": "Rhythm game addon and OBS heart-rate overlay",
                "operatingSystem": data["requirements"]["platforms"], "inLanguage": "en",
                "softwareVersion": release["tag"].removeprefix("v"),
                "softwareRequirements": "Tested with ITGmania 1.3.0 and Simply Love 5.9.0; an active HypeRate broadcast is required.",
                "featureList": data["features"], "isAccessibleForFree": True,
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                "publisher": {"@id": org_id}, "license": "https://github.com/HypeRate/itgmania/blob/main/LICENSE",
                "downloadUrl": release_url, "installUrl": base + "#install", "releaseNotes": release_url,
                "sameAs": ["https://github.com/HypeRate/itgmania"],
                "softwareHelp": {"@type": "CreativeWork", "url": "https://github.com/HypeRate/itgmania#quick-start"},
                "screenshot": base + "assets/images/itgmania-banner.png"}
    faq = {"@type": "FAQPage", "@id": base + "#faq", "url": base + "#faq", "name": data["name"] + " FAQ",
           "inLanguage": "en", "isPartOf": {"@id": website_id}, "about": {"@id": app_id}, "mainEntity": questions}
    page = {"@type": "WebPage", "@id": base + "#webpage", "url": base, "name": data["title"],
            "inLanguage": "en", "dateModified": data["lastReviewed"], "isPartOf": {"@id": website_id},
            "mainEntity": {"@id": app_id}, "hasPart": {"@id": faq["@id"]}}
    about_page = {"@type": "AboutPage", "@id": base + "about/#webpage", "url": base + "about/",
                  "name": "About " + data["name"], "inLanguage": "en", "about": {"@id": app_id},
                  "publisher": {"@id": org_id}, "isPartOf": {"@id": website_id}, "dateModified": data["lastReviewed"]}
    html = inject_schema(html, [organization, website, software, page, faq])
    about = inject_schema(about, [organization, website, software, about_page])
    summary = {"schemaVersion": 1, "name": data["name"], "url": base, "language": "en",
               "description": data["description"], "publisher": {"name": pub["name"], "url": pub["url"]},
               "version": software["softwareVersion"], "lastReviewed": data["lastReviewed"],
               "requirements": data["requirements"], "features": data["features"], "limitations": data["limitations"],
               "contact": {"email": pub["email"], "issues": "https://github.com/HypeRate/itgmania/issues/new/choose"},
               "sources": data["sources"], "links": {"about": base + "about/", "faq": base + "ai/faq.json",
                   "software": base + "ai/service.json", "releases": base + "feed.xml", "llms": base + "llms.txt"}}
    service = {"@context": "https://schema.org", **software,
               "publisher": organization, "dateModified": data["lastReviewed"]}
    faq_file = {"@context": "https://schema.org", **faq,
                "about": {"@type": "SoftwareApplication", "name": data["name"], "url": base}}

    overview = f'# {data["name"]}\n\n> {data["description"]}\n\n'
    overview += f'Canonical website: {base}\nReviewed: {data["lastReviewed"]}\nCurrent release: {release["tag"]}\n\n'
    overview += '## Capabilities\n\n' + '\n'.join('- ' + x for x in data["features"]) + '\n\n'
    overview += '## Compatibility and limitations\n\n' + '\n'.join('- ' + x for x in data["limitations"]) + '\n\n'
    overview += '## Installation\n\nDownload the standalone installer, quit ITGmania, select its game folder and choose Install / Update. Start ITGmania, press F8, enter the HypeRate device/session ID and press Enter. Press F9 to edit the display.\n\n'
    overview += '## OBS overlay\n\nStart OBS pulse band in the desktop app. Add http://127.0.0.1:8123/overlay as a 1080 x 360 OBS browser source. Keep the desktop app open. The in-game module works independently.\n\n'
    overview += '## Frequently asked questions\n\n'
    overview += '\n\n'.join(f'### {q["name"]}\n\n{q["acceptedAnswer"]["text"]}\n\nSource: {q["@id"]}' for q in questions)
    overview += f'\n\n## Publisher and sources\n\nHypeRate: {pub["url"]}\nContact: {pub["email"]}\nAbout: {base}about/\n' + '\n'.join(data["sources"]) + '\n'
    llms = f'# {data["name"]}\n\n> {data["description"]}\n\nBase URL: {base}\n\n'
    llms += 'The publisher is HypeRate. This addon is built and tested with ITGmania 1.3.0 and Simply Love 5.9.0. The optional OBS band is a local browser source. Website examples use synthetic data. Original addon code is MIT-licensed; third-party artwork and fonts retain their own licenses.\n\n'
    llms += '## Product documentation\n\n' + '\n'.join([
        f'- [Product guide]({base}overview.txt): Capabilities, requirements, installation, OBS and full FAQs.',
        f'- [About and contact]({base}about/overview.txt): Publisher, validation scope and support.',
        f'- [Product summary]({base}ai/summary.json): Machine-readable product facts and limitations.',
        f'- [FAQ]({base}ai/faq.json): The same questions and answers visible on the homepage.',
        f'- [Software capabilities]({base}ai/service.json): Schema.org SoftwareApplication.',
        f'- [Releases RSS]({base}feed.xml): Published addon releases.',
    ]) + '\n\n## Primary sources\n\n'
    llms += '\n'.join([
        '- [Addon documentation](https://raw.githubusercontent.com/HypeRate/itgmania/main/README.md): Installation, configuration and limitations.',
        '- [Validation notes](https://raw.githubusercontent.com/HypeRate/itgmania/main/VALIDATION.md): Checks and platform test scope.',
        '- [Release notes](' + release_url + '): Current verified installers.',
        '- [HypeRate](https://www.hyperate.io/about-us.html): Publisher and public contact.',
    ]) + '\n'
    ai_policy = f'''# Informational discovery hints. This format is experimental, not an access-control standard.
# robots.txt remains the crawl-access policy. Existing licenses remain unchanged.
Site-Name: {data["name"]}
Site-URL: {base}
Robots: {base}robots.txt
Sitemap: {base}sitemap.xml
Documentation: {base}llms.txt
Summary: {base}ai/summary.json
Contact: mailto:{pub["email"]}
Indexing: allow-public-documentation
Summarization: allow-public-documentation
Training: unspecified
# No new training license or rights to third-party artwork are granted by this file.
'''
    rss = ET.Element('rss', {'version': '2.0', 'xmlns:atom': 'http://www.w3.org/2005/Atom'})
    channel = ET.SubElement(rss, 'channel')
    for key, value in [('title', data['name'] + ' releases'), ('link', base),
                       ('description', 'Published releases of the HypeRate for ITGmania addon and OBS overlay.'), ('language', 'en')]:
        ET.SubElement(channel, key).text = value
    ET.SubElement(channel, 'atom:link', {'href': base + 'feed.xml', 'rel': 'self', 'type': 'application/rss+xml'})
    item = ET.SubElement(channel, 'item')
    for key, value in [('title', data['latestRelease']['title']), ('link', release_url),
                       ('description', data['latestRelease']['summary']),
                       ('pubDate', format_datetime(datetime.fromisoformat(data['latestRelease']['publishedAt'].replace('Z', '+00:00'))))]:
        ET.SubElement(item, key).text = value
    ET.SubElement(item, 'guid', {'isPermaLink': 'true'}).text = release_url
    feed = '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(rss, encoding='unicode') + '\n'
    ET.fromstring(feed)  # Ensure namespace use and XML escaping remain valid.
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for path in ('', 'about/'):
        sitemap += f'  <url><loc>{escape(base + path)}</loc><lastmod>{data["lastReviewed"]}</lastmod></url>\n'
    sitemap += '</urlset>\n'
    about_text = re.search(r'<main[^>]*>(.*?)</main>', about, re.S)[1]
    about_text = re.sub(r'</(?:p|li|h1|h2|h3|tr)>', '\n\n', about_text)
    about_plain = '\n\n'.join(plain(line) for line in about_text.split('\n\n') if plain(line))
    return {"index.html": html, "about/index.html": about, "ai/summary.json": dump(summary),
            "ai/faq.json": dump(faq_file), "ai/service.json": dump(service), "overview.txt": overview,
            "about/overview.txt": '# About ' + data['name'] + '\n\n' + about_plain + '\n',
            "llms.txt": llms, ".well-known/ai.txt": ai_policy, "feed.xml": feed, "sitemap.xml": sitemap}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    stale = []
    for name, content in make_files().items():
        path = SITE / name
        if args.check:
            if not path.is_file() or path.read_text(encoding='utf-8') != content:
                stale.append(name)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding='utf-8')
    if stale:
        print('Stale discovery files: ' + ', '.join(stale), file=sys.stderr)
        print('Run python3 maintenance/site_metadata.py and commit the generated files.', file=sys.stderr)
        return 1
    print('Discovery metadata matches visible FAQs, product facts and the current release.' if args.check else 'Generated public discovery metadata.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
