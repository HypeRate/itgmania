# ITGmania landing page

English, buildless static site for **https://itgmania.hyperate.io/**. Serve this directory with any static HTTP server. No npm dependencies, visitor accounts, analytics scripts, API keys or live HypeRate connection are used. The interactive chart, animated hero and OBS layout preview are explicitly labelled sample data. Both animated previews use a periodic synthetic pulse with a matching 60-second trace and 30-second change. Their hearts beat at the displayed BPM; game notes scroll toward the receptors. The OBS preview shows the band between an illustrated foot camera and game capture. A Pause / Play button controls the preview. It starts paused for reduced-motion preferences and suspends while offscreen or in a hidden tab.

Local preview: `python3 -m http.server 4183 --directory site` from the repository root.

Production uses the existing HypeRate Coolify server: public GitHub repository `HypeRate/itgmania`, branch `main`, **Static** build strategy, base directory `/site`, nginx on port 80. Domain: `https://itgmania.hyperate.io`. Only this directory is published; addon sources, local research and installer build output are excluded.

`release.json` contains the current verified installer version and asset suffixes. Update this manifest and the HTML fallback URLs after all four native installers of a new release have been published. The HTML retains versioned URLs for visitors without JavaScript. No GitHub API calls are made from visitors’ browsers.

Screenshots in `assets/images` duplicate the public documentation images and show simulated readings/example installation paths. Game artwork and in-game fonts belong to their respective owners; fonts depicted in screenshots are not redistributed as web fonts.

Self-hosted Lilita One and Nunito fonts are licensed under the SIL Open Font License. License texts are in `assets/fonts/`.

## Search and AI discovery maintenance

Product facts live in `content.json`, release asset selection in `release.json`, and FAQ answers in the visible homepage HTML. After changing them, run `python3 maintenance/site_metadata.py` from the repository root and commit its outputs. Run `python3 maintenance/site_metadata.py --check` to verify consistency; CI runs the same check. Keep the visible About-page review date and release facts accurate when updating `content.json`.

The generated files are inline JSON-LD, `llms.txt`, public plain-text guides, the three `/ai/*.json` files, the release RSS feed and the sitemap. The experimental `/.well-known/ai.txt` points to public documentation and preserves existing licensing; `robots.txt` remains the crawler policy. No training permission is inferred from this file.

The visible FAQ form implements the `SearchAction` URL, works with ordinary keyboard/browser interaction, and has declarative WebMCP annotations for browsers that support them. Native WebMCP invocation is experimental; it is not required for search or crawling.

The new foot-camera illustration is in `assets/images/foot-camera.jpg`. It is labelled as an illustration, not gameplay footage. Implementation decisions, sources, the 17-item audit mapping and the image-generation prompt are recorded in `docs/WEBSITE.md` at the repository root.
