# Website discovery and artwork

The English landing page is published at **https://itgmania.hyperate.io/** from `site/`. This change addresses the supplied discovery audit with accurate public documentation and functioning user interfaces. No new audit score, ranking improvement or search-engine indexing result is claimed.

## Audit recommendations

| # | Recommendation | Implementation |
| --- | --- | --- |
| 1 | llms.txt | `/llms.txt` links to concise product documentation, FAQs, capabilities and primary project sources. It is an organizational aid, not a ranking guarantee. |
| 2 | WebSite schema | Inline JSON-LD on the homepage and About page identifies the product website and publisher. |
| 3 | FAQPage schema | All nine visible FAQ answers are represented verbatim as plain text in JSON-LD and `/ai/faq.json`. |
| 4 | Organization schema | HypeRate, its official URL, official logo, public email and confirmed profiles are included. |
| 5 | RSS discovery | `/feed.xml` contains the verified v0.7.1 release, its actual publication time and release URL. Both HTML pages link to it in `<head>`. Add future release items deliberately; do not manufacture news or freshness timestamps. |
| 6 | AI crawler hints | `/.well-known/ai.txt` is explicitly experimental and informational. It points to `robots.txt`, the sitemap and product documentation; training is unspecified and licenses are unchanged. |
| 7 | Product summary | `/ai/summary.json` identifies the software, publisher, verified compatibility, version, sources and limitations. |
| 8 | Structured FAQs | `/ai/faq.json` is generated from the visible homepage questions and answers. |
| 9 | Capabilities | `/ai/service.json` uses `SoftwareApplication`, accurately describing an addon rather than inventing a hosted service. |
| 10 | Consistent entity names | Title, Open Graph title, visible H1 and software/website schemas identify **HypeRate for ITGmania**. The publishing Organization remains **HypeRate**; the product and publisher are related entities, not interchangeable names. |
| 11 | sameAs | Confirmed HypeRate GitHub and X profiles are linked. No unverified Wikipedia, Wikidata, LinkedIn or Crunchbase identity is invented. |
| 12 | Visible About page | `/about/` is linked in the footer and documents the publisher, contact, compatibility, validation, licensing and release. |
| 13 | Contact validation | A `ContactPoint` uses `hello@hyperate.io`, also published on HypeRate’s official About page and visible on this site. No address or phone number is guessed. |
| 14 | SearchAction | `/?q={search_term_string}#faq` performs a real FAQ search, including direct links, no-result feedback, reset and browser history. All answers are available without JavaScript. |
| 15 | Form semantics | A visible search label, named input, submit button and announced result status support keyboard users and agents. |
| 16 | WebMCP | The real search form has `toolname`, `tooldescription`, parameter description and guarded `respondWith` handling. Browser support is experimental; normal search works independently. No decorative tool attributes are placed on download links. |
| 17 | Repeated wording | Copy is more specific about the addon, compatibility and OBS. The local visible-HTML word count reports “your” at about 1.16%; the supplied audit tool may tokenize differently. The goal is readable copy, not a keyword-density target. |

`SoftwareApplication` and `AboutPage` markup supplement the requested types. No fabricated reviews, ratings, certifications, adoption figures or universal compatibility claims are included.

## Consistency and maintenance

Run from the repository root:

```sh
python3 maintenance/site_metadata.py
python3 maintenance/site_metadata.py --check
```

The generator reads `site/content.json`, `site/release.json` and the visible FAQ HTML. It produces inline schemas, the sitemap, RSS, plain-text guides and AI discovery documents. CI rejects stale generated outputs. Publication/review dates are explicit verified inputs; rerunning the generator does not make old content appear newly published.

For a release update, verify all four installer assets, update release metadata and the visible About release section, regenerate discovery files, and check the download fallbacks in the HTML. The in-game module and installer runtime do not depend on these website maintenance files.

## Primary references

- [Google guidance for generative AI search](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide): accurate, useful, accessible content and ordinary SEO remain the foundation.
- [llms.txt proposal](https://llmstxt.org/): concise context and links; distinct from crawler access controls.
- [Schema.org SoftwareApplication](https://schema.org/SoftwareApplication) and [FAQPage](https://schema.org/FAQPage): software facts and public FAQ semantics. Valid schema does not guarantee a Google rich result.
- [Chrome declarative WebMCP](https://developer.chrome.com/docs/ai/webmcp/declarative-api): form annotations and optional agent responses.
- [Official HypeRate About/contact page](https://www.hyperate.io/about-us.html), [HypeRate GitHub organization](https://github.com/HypeRate), and the official homepage’s X link confirm the publisher facts used here.
- [v0.7.1 release](https://github.com/HypeRate/itgmania/releases/tag/v0.7.1) and [project validation](../VALIDATION.md) provide the version, publication date and test scope.

## Foot-camera artwork

Asset: `site/assets/images/foot-camera.jpg`. Created with the built-in Imagegen tool, then converted to a web-sized JPEG. It depicts recognizable sneakers, socks and lower legs on an arcade dance pad. The website labels it as an illustration and uses synthetic pulse readings; it is not presented as recorded gameplay.

Final generation prompt:

> Use case: stylized-concept. Asset type: a wide 16:9 horizontal foot-camera illustration for the existing dark navy HypeRate ITGmania website. Generate ONLY the camera scene, no website, no interface, no lettering. Show two unmistakably recognizable human feet wearing modern athletic sneakers with rounded toe boxes, stitched side panels, white rubber soles, clear shoelaces and ankle collars, short white socks and lower legs entering the bottom edge. Player's-eye overhead view with toes pointing toward the top of the frame, both shoes completely visible on a metal arcade dance pad with four directional arrow panels. One shoe has hot pink accents and the other cyan accents; dark navy pad and background, muted metallic grid, gentle cyan and magenta light. Clean premium 3D editorial illustration with enough realistic anatomy and shoe detail that this reads immediately as a dancer's feet, rather than abstract shapes. No brand logos, no text, no charts or numbers, no extra feet, no hands. Full bleed landscape image; important content in the central 80 percent.

## Validation scope

Local checks cover generated-file freshness; JSON/XML parsing; internal links and assets; actual query filtering, no-result feedback, reset and shareable query URLs; desktop and mobile layouts; and the visible About page. Native WebMCP agent invocation is not available in the tested browser and is not claimed as tested. Public HTTPS, response MIME types and deployed file hashes are checked after publication. An external GEO score and search-engine indexing require a fresh external audit/crawl.
