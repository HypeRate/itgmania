# ITGmania landing page

English, buildless static site for **https://itgmania.hyperate.io/**. Serve this directory with any static HTTP server. No npm dependencies, visitor accounts, analytics scripts, API keys or live HypeRate connection are used. The interactive chart is explicitly labelled sample data.

Local preview: `python3 -m http.server 4183 --directory site` from the repository root.

Production uses the existing HypeRate Coolify server: public GitHub repository `HypeRate/itgmania`, branch `main`, **Static** build strategy, base directory `/site`, nginx on port 80. Domain: `https://itgmania.hyperate.io`. Only this directory is published; addon sources, local research and installer build output are excluded.

`release.json` contains the current verified installer version and asset suffixes. Update this manifest and the HTML fallback URLs after all four native installers of a new release have been published. The HTML retains versioned URLs for visitors without JavaScript. No GitHub API calls are made from visitors’ browsers.

Screenshots in `assets/images` duplicate the public documentation images and show simulated readings/example installation paths. Game artwork and in-game fonts belong to their respective owners; fonts depicted in screenshots are not redistributed as web fonts.

Self-hosted Lilita One and Nunito fonts are licensed under the SIL Open Font License. License texts are in `assets/fonts/`.
