import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ProfilePageTests(unittest.TestCase):
    def test_menu_links_to_profile_for_both_builds(self):
        for name in ('tracker.html', 'docs/tracker.html'):
            html = (ROOT / name).read_text(encoding='utf-8')
            nav = html.split('id="dashboard-nav"', 1)[1].split('</nav>', 1)[0]
            link = re.search(r'<a [^>]*href="index\.html"[^>]*>', nav)
            self.assertIsNotNone(link, name)
            self.assertNotIn('data-tab', link.group(0), 'must be a normal link, not a tab')
            self.assertIn('Profile &amp; achievements', nav)

    def test_profile_page_and_photos_are_published_in_docs(self):
        for name in ('index.html', 'docs/index.html'):
            self.assertTrue((ROOT / name).exists(), name)
        html = (ROOT / 'docs/index.html').read_text(encoding='utf-8')
        photos = set(re.findall(r'src="(images/profile/[^"]+)"', html))
        self.assertGreaterEqual(len(photos), 4)
        for photo in photos:
            self.assertTrue((ROOT / 'docs' / photo).exists(), photo)
            self.assertTrue((ROOT / photo).exists(), photo)

    def test_profile_is_home_page_and_links_to_tracker(self):
        html = (ROOT / 'docs/index.html').read_text(encoding='utf-8')
        self.assertIn('href="tracker.html"', html)
        self.assertIn('<title>Aidan Seaton | Swimmer, Team Jamaica</title>', html)
        self.assertNotIn('id="dashboard-nav"', html, 'home page must be the profile, not the tracker')
        tracker = (ROOT / 'docs/tracker.html').read_text(encoding='utf-8')
        self.assertIn('id="dashboard-nav"', tracker)

    def test_old_profile_url_redirects_home(self):
        html = (ROOT / 'docs/profile.html').read_text(encoding='utf-8')
        self.assertIn('url=./', html)

    def test_old_tracker_tab_links_redirect_to_tracker(self):
        html = (ROOT / 'docs/index.html').read_text(encoding='utf-8')
        self.assertIn('location.replace("tracker.html"', html)

    def test_root_and_docs_copies_match(self):
        for name in ('index.html', 'tracker.html', 'profile.html'):
            self.assertEqual((ROOT / name).read_bytes(), (ROOT / 'docs' / name).read_bytes(), name)


if __name__ == '__main__':
    unittest.main()


class ProfileStoryPlaceholderTests(unittest.TestCase):
    def test_unfilled_placeholders_never_visible(self):
        for name in ('index.html', 'docs/index.html'):
            text = (ROOT / name).read_text(encoding='utf-8')
            visible = re.sub(r'<!--.*?-->', '', text, flags=re.S)
            self.assertNotIn('[FILL IN', visible, f'{name}: unfilled placeholder is visible on the page')
            self.assertIn('<section id="story">', visible, name)
