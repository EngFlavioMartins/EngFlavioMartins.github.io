"""Regression checks for the requested unified findings section."""
import re
import subprocess
from collections import Counter
import unittest
from build_pages import home_page, publications_page, cv_page
from studies import STUDIES
from check_openonda_protected import check
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = '5006ea53fb5a589b77347d386fd563382ea464a0'


class FindingsTests(unittest.TestCase):
    def test_all_publication_and_code_links_survive(self):
        before = subprocess.check_output(['git', 'show', f'{BASELINE}:index.html'], cwd=ROOT).decode()
        after = (ROOT / 'index.html').read_text()
        def references(html):
            return re.findall(r'href="(https://(?:doi.org|arxiv.org|github.com/EngFlavioMartins/)[^"]+)"', html)
        # Links may be added. Papers whose homepage post was removed (no public code) must still be
        # listed on the publications page.
        missing = Counter(references(before)) - Counter(references(after))
        publications = (ROOT / 'publications/index.html').read_text()
        lost = [link for link in missing
                if re.sub(r'^https://(doi.org/|arxiv.org/abs/)', '', link) not in publications]
        self.assertFalse(lost, f'links removed: {sorted(lost)}')

    def test_gallery(self):
        html = (ROOT / 'index.html').read_text()
        self.assertEqual(html.count('<video '), 10)
        self.assertEqual(html.count('preload="none"'), 10)
        self.assertNotIn('autoplay', html)
        self.assertEqual(html.count('class="legend"'), 10)
        self.assertEqual(html.count('class="finding"'), 10)
        for study in STUDIES:
            name = study['name']
            self.assertIn(f'href="#{study["slug"]}"', html)
            self.assertIn(f'id="{study["slug"]}"', html)
            self.assertIn(f'aria-describedby="caption-{name}"', html)
            for ext in ('mp4', 'webm', 'png'):
                self.assertIn(f'/assets/figures/{name}.{ext}', html)

    def test_upright_type(self):
        css = (ROOT / 'assets/styles.css').read_text()
        self.assertNotIn('italic', css)
        for path in ('index.html', 'publications/index.html', 'cv/index.html'):
            self.assertIsNone(re.search(r'<(i|em|cite)[ >]', (ROOT / path).read_text()))

    def test_public_media(self):
        check()

    def test_generated_pages_are_current(self):
        for path, make in [('index.html', home_page), ('publications/index.html', publications_page),
                           ('cv/index.html', cv_page)]:
            html = (ROOT / path).read_text()
            self.assertEqual(html, make())
            self.assertIn('commons.wikimedia.org', html)
            self.assertIn('mailto:f.m.martins@tudelft.nl', html)
            self.assertNotIn('outlook.com', html)
            self.assertNotIn('/projects/', html)

    def test_panorama(self):
        for render in (home_page, publications_page, cv_page):
            html = render()
            self.assertIn('class="panorama"', html)
            self.assertIn('facchinetti-lagoa-2400.webp', html)
            self.assertIn('facchinetti-lagoa-1200.webp', html)
            self.assertIn('Nicola Facchinetti', html)

    def test_main_palette_contrast(self):
        css = (ROOT / 'assets/styles.css').read_text()
        for name in ('ink', 'label', 'muted', 'quiet', 'navy'):
            colour = re.search(rf'--{name}:\s*(#[0-9a-f]{{6}})', css)[1]
            rgb = [int(colour[i:i+2], 16)/255 for i in (1, 3, 5)]
            linear = [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in rgb]
            luminance = sum(v*w for v, w in zip(linear, [.2126, .7152, .0722]))
            self.assertGreater(1.05/(luminance + .05), 4.5, name)


if __name__ == '__main__':
    unittest.main()
