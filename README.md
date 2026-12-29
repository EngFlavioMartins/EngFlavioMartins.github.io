# Flavio A. C. Martins

Static portfolio for GitHub Pages. The pages at /, /publications/ and /cv/ use root-relative links. Serve the repository over HTTP for local review.

## Edit and check

Edit the shared templates, bibliography and CV in tools/build_pages.py. Figure titles, captions, scientific context, units, tick positions and paper links are in tools/studies.py. Edit assets/styles.css for layout and assets/site.js for figure controls.

    python3 tools/build_pages.py
    python3 tools/check_static_site.py
    python3 tools/check_openonda_protected.py
    python3 -m unittest discover -s tools -p test_findings.py
    python3 tools/serve.py 8000

The site and these checks need only Python 3 and a browser. The older illustration tests also use Matplotlib and NumPy.

## Release files

Keep working drafts and render sources outside this repository. A branch-based Pages deployment can expose files even if no page links to them. Review new public figures and CV exports individually before updating tools/public-media.json with their SHA-256 digests. The media check verifies the approved files and the journal citation. It cannot determine publication status or review new prose.

To package just the reviewed web files, run the following command with a new destination outside this repository.

    python3 tools/check_openonda_protected.py --zip ../portfolio-site.zip

Extract the ZIP and serve its root. The command does not publish or change the Pages settings.

## Figures

Each study uses a 1280 × 600 PNG poster and silent MP4 and WebM files of identical dimensions. Do not burn the legend into the image. The browser draws text as HTML, using the same annotations at rest and during playback. Include the quantity, normalisation, direction and colour range in the figure metadata. Verify tick positions against the same camera projection at phone and desktop sizes. Posters load shortly before a post scrolls into view, and each video plays once when most of it is visible. Reduced-motion and data-saver settings turn that off.

Source Serif 4 and Source Sans 3 are hosted locally with their licences in assets/fonts. The site uses upright type only. tools/make_logo.py draws the FM monogram from the same serif. The masthead uses two sizes of Nicola Facchinetti’s Rio landscape. The title in the masthead opens the whole painting. The footer links the source. The CV page switches between professional and academic views and links the corresponding PDF in downloads.
