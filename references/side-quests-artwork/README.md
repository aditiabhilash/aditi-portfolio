# Side quests — artwork source pack
This ZIP contains a manifest, source credits, and a downloader, not the original image binaries. The city image source pages were verified, but the downloads could not be performed in ChatGPT's environment.

## Use with Claude Code
1. Extract this folder into the already ignored project-root references/ directory.
2. In the extracted directory, run: python3 download_assets.py
3. Inspect the five photographs in postcards/. If using them publicly, include the attribution in SOURCES.md and mark any cropping/color grading. Retain the appropriate image licenses.
4. Optional: run python3 download_assets.py --album-references to download available official Spotify artwork thumbnails into private-album-references/. These are for private inspection only; the artwork's publication permission has not been verified. Thumbnail size is not guaranteed. No music/audio is downloaded.
5. Do not commit references/ or copy unapproved album artwork into dist/ or another public path.
6. The Bay Area postcard should continue to use your own Golden Gate Bridge photograph, not a replacement.

If a source refuses the downloader, open its source page in SOURCES.md and download the photo manually. The script reports failures and never substitutes another photograph silently.

Suggested Claude instruction:
"Read references/side-quests-artwork/SOURCES.md and manifest.json. Run the provided downloader for the city photos, inspect them, and use the approved images with a cohesive warm film treatment and source attribution. Keep my Bay Area photo. For the eight albums, preserve the selected titles and link each typographic sleeve to its official Spotify album page; keep cover thumbnails private until publication rights are confirmed. Do not commit or deploy without my review."
