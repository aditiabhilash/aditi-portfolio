# Aditi Abhilash | Portfolio

A personal portfolio covering product, engineering and research work, designed in Figma and generated as a fast, dependency-free static website.

![Portfolio homepage](docs/homepage.png)

## Case studies

| Project | Context | Focus |
| --- | --- | --- |
| EMG biofeedback platform | Harvard Bionics Lab | Healthtech, product development |
| Robotic workcell optimization | Amazon Robotics | Operations, mechanical design |
| Autonomous scoring robot | Georgia Tech | Robotics, program execution |
| Robotic motion control | Georgia Tech | MATLAB, experimental validation |
| Bloodworm eversion and soft robotics | Hu Lab | Kinematics, [published research](https://doi.org/10.1088/1748-3190/ae5e34) |
| Product analytics | IDREEM Lab | Clustering, survey design |
| Robotic manufacturing | Boeing MRDC | Digital modeling, fixture design |
| Systems modeling | ASDL / NASA AAM | SysML, systems engineering |

Two further projects, signal and relay, are in progress.

## Highlights

- **Design fidelity.** Position, size, color, type and copy come from the Figma layers instead of being recreated by hand.
- **Interactive wireframes.** The homepage line art is drawn on canvas from the original Figma curves. The hero leans toward the cursor and can be dragged to rotate in 3D, and pointing at product, strategy or engineering reshapes it. Clicking one opens a short description beside the words.
- **Considered motion.** Scroll reveals, count-up metrics, section navigation and page transitions, all switched off for visitors who prefer reduced motion.
- **Responsive.** Exact Figma proportions on desktop, with separate layouts for tablet and phone.
- **No runtime dependencies.** No framework, package manager or third-party scripts.

## Technology

| Area | Tools |
| --- | --- |
| Site | HTML, CSS, JavaScript, Canvas API, View Transitions API |
| Generator | Python 3 standard library |
| Design source | Figma, read through the Figma MCP server or REST API |
| Assets | WebP animation, subset Inter web fonts |

## Figma-to-code workflow

Figma is the source of truth. Reading from it never changes the design file.

```text
Figma design
   |  read layers, styles and images
   v
Layer data      src/figma.json, dist/assets/cases/*/data.json
   |  python3 src/build.py
   v
Static site     dist/
```

1. **Read.** Layers are saved as structured data: geometry, auto layout, fills, text styles and copy.
2. **Generate.** `src/figma_home.py` builds the homepage and `src/figma_case.py` builds the case studies. Sizes are expressed relative to the 1440px Figma frame, so the layout scales with the window.
3. **Enhance.** Hand-written CSS and JavaScript add the smaller layouts and the interactions.
4. **Check.** Pages are compared with Figma renders for section height and visual difference.

### Updating the homepage

This needs a Figma personal access token with the `file_content:read` and `file_metadata:read` scopes, and access to the design file.

```sh
python3 src/figma_sync.py --setup    # once; stores the token in .env, which Git ignores
python3 src/figma_sync.py            # pull the latest design and rebuild
python3 src/figma_sync.py --watch    # preview at http://localhost:8000 and follow Figma edits
```

Pillow is optional. With it installed, new GIFs are converted to smaller WebP files.

### Updating the case studies

1. Run `src/figma_export.js` through the Figma MCP server's `use_figma` tool, once per Figma page.
2. Save the returned JSON and import it with `python3 src/figma_import.py export.json`.
3. Rebuild with `python3 src/build.py`.

## Local development

Requires Python 3.9 or later. There is nothing to install.

```sh
git clone https://github.com/aditiabhilash/aditi-portfolio.git
cd aditi-portfolio
python3 src/preview.py
```

Open <http://127.0.0.1:8001>. After changing the generator, layer data or links, run `python3 src/build.py` and refresh.

## Project structure

```text
dist/                      The finished site, ready for any static host
  index.html               Homepage (generated)
  case-studies/            Case-study pages (generated)
  side-quests/             Personal page (generated)
  assets/
    figma.css              Homepage layout (generated)
    wireframe-data.js      Homepage curves (generated)
    home.css, case.css     Smaller layouts and shared styles
    motion.css, site.js    Shared interactions
    home-motion.css, home.js, about-morph.js  Homepage interactions
    cases/                 Case-study layer data and images
    side-quests.css, .js   The personal page
    home/, side-quests/, fonts/  Media and fonts
src/
  build.py                 Generates the site
  figma_home.py            Figma layers to homepage
  strategy.py, strategy.json  Strategy section, until it is in Figma
  lowercase.py             Lowercase style, and the names that keep capitals
  figma_case.py            Figma layers to case studies
  figma_sync.py            Homepage sync through the Figma REST API
  figma_export.js          Case-study export, run inside Figma
  figma_import.py          Case-study import
  figma-links.json         Which card opens which case study
  contact.json             Contact links
  interests.json           Text behind the three hero words
  briefs.json              Summaries on the project cards
  preview.py               Local preview server
  wording.json             Homepage text newer than the Figma file
  side_quests.py, side-quests.json  The personal page: albums, postcards, photo settings and note
```

Files marked as generated are overwritten on every build.

## Deployment

Point any static host at `dist`. No build command is needed.

## Contact

[LinkedIn](https://www.linkedin.com/in/aabhilash6/) | [GitHub](https://github.com/aditiabhilash)
