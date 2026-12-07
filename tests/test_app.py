"""
Unit tests for the Flask application routes and functionality.
Tests all pages, metadata rendering, image embedding, and the contact links.
"""
import json
from pathlib import Path

import pytest

CONTENT = json.loads((Path(__file__).parent.parent / 'content.json').read_text())
CONTACT_URLS = [
    link['url']
    for group in CONTENT['contact_links']
    for link in group['links']
]


class TestRoutes:
    """Test suite for all application routes."""

    def test_index_route(self, client):
        """Test the index (home) page route."""
        response = client.get('/')
        assert response.status_code == 200
        assert b'Corey Pellizzi' in response.data
        assert b'Comedian' in response.data

    def test_bio_route(self, client):
        """Test the biography page route."""
        response = client.get('/bio')
        assert response.status_code == 200
        assert b'About' in response.data or b'Biography' in response.data

    def test_portfolio_route(self, client):
        """Test the portfolio page route."""
        response = client.get('/portfolio')
        assert response.status_code == 200
        assert b'Portfolio' in response.data or b'portfolio' in response.data

    def test_projects_route(self, client):
        """Test the projects page route."""
        response = client.get('/projects')
        assert response.status_code == 200
        assert b'Projects' in response.data or b'projects' in response.data

    def test_contact_route_get(self, client):
        """Test the contact page GET request."""
        response = client.get('/contact')
        assert response.status_code == 200
        assert b'Contact' in response.data
        assert b'contact' in response.data.lower()

    def test_contact_route_rejects_post(self, client):
        """The contact page offers links, not a form, so it accepts GET only."""
        response = client.post('/contact', data={
            'name': 'Test User',
            'email': 'test@example.com',
            'message': 'Test message content'
        })
        assert response.status_code == 405

    def test_404_not_found(self, client):
        """Test 404 error page for non-existent route."""
        response = client.get('/nonexistent')
        assert response.status_code == 404

    def test_invalid_method(self, client):
        """Test invalid HTTP method."""
        response = client.put('/contact')
        assert response.status_code == 405  # Method Not Allowed


class TestMetadata:
    """Test suite for metadata rendering and SEO tags."""

    def test_index_metadata(self, client):
        """Test metadata tags on index page."""
        response = client.get('/')
        assert response.status_code == 200
        data = response.data.decode('utf-8')

        # Check for meta tags
        assert 'name="description"' in data
        assert 'name="keywords"' in data
        assert 'property="og:title"' in data
        assert 'property="og:description"' in data
        assert 'property="og:image"' in data

    def test_bio_metadata(self, client):
        """Test metadata tags on bio page."""
        response = client.get('/bio')
        assert response.status_code == 200
        data = response.data.decode('utf-8')

        # Check for meta tags
        assert 'name="description"' in data
        assert 'property="og:title"' in data

    def test_portfolio_metadata(self, client):
        """Test metadata tags on portfolio page."""
        response = client.get('/portfolio')
        assert response.status_code == 200
        data = response.data.decode('utf-8')

        # Check for meta tags
        assert 'name="description"' in data
        assert 'property="og:image"' in data

    def test_projects_metadata(self, client):
        """Test metadata tags on projects page."""
        response = client.get('/projects')
        assert response.status_code == 200
        data = response.data.decode('utf-8')

        # Check for meta tags
        assert 'name="keywords"' in data
        assert 'property="og:url"' in data

    def test_contact_metadata(self, client):
        """Test metadata tags on contact page."""
        response = client.get('/contact')
        assert response.status_code == 200
        data = response.data.decode('utf-8')

        # Check for meta tags
        assert 'name="description"' in data
        assert 'property="og:title"' in data

    def test_twitter_card_tags(self, client):
        """Test Twitter Card meta tags are present."""
        response = client.get('/')
        assert response.status_code == 200
        data = response.data.decode('utf-8')

        # Check for Twitter Card tags
        assert 'name="twitter:card"' in data
        assert 'name="twitter:title"' in data
        assert 'name="twitter:creator"' in data

    def test_open_graph_tags(self, client):
        """Test Open Graph meta tags are present."""
        response = client.get('/')
        assert response.status_code == 200
        data = response.data.decode('utf-8')

        # Check for Open Graph tags
        assert 'property="og:type"' in data
        assert 'property="og:site_name"' in data
        assert 'rel="canonical"' in data


class TestImageEmbedding:
    """Test suite for image embedding and display."""

    def test_images_in_static_directory(self, client):
        """Test that images are referenced in responses."""
        response = client.get('/')
        assert response.status_code == 200
        data = response.data.decode('utf-8')

        # Check for image references
        assert '/static/images/' in data

    def test_portfolio_items_have_images(self, client):
        """Test that portfolio page references images."""
        response = client.get('/portfolio')
        assert response.status_code == 200
        data = response.data.decode('utf-8')

        # Check for image references
        assert '/static/images/' in data

    def test_projects_have_images(self, client):
        """Test that projects page references images."""
        response = client.get('/projects')
        assert response.status_code == 200
        data = response.data.decode('utf-8')

        # Check for image references
        assert '/static/images/' in data or 'alt=' in data


class TestCardImages:
    """Card images ship as WebP variants, with the original as the fallback."""

    def test_card_webp_filter_lists_variants(self, app):
        """The filter returns width descriptors for a source that has variants."""
        with app.test_request_context():
            srcset = app.jinja_env.filters['card_webp'](
                '/static/images/thumbnail_for_odyssey.png')
        assert '-400w.webp 400w' in srcset
        assert '-800w.webp 800w' in srcset

    def test_card_webp_filter_keeps_animation(self, app):
        """An animated source maps to its single WebP file, not width variants."""
        with app.test_request_context():
            srcset = app.jinja_env.filters['card_webp']('/static/images/corky-eye-pizza.gif')
        assert srcset == '/static/images/cards/corky-eye-pizza.webp'

    def test_card_webp_filter_returns_empty_without_variants(self, app):
        """An image with no generated variant falls back to the original alone."""
        with app.test_request_context():
            assert app.jinja_env.filters['card_webp']('/static/images/favicon-256.png') == ''

    def test_cards_render_a_webp_source_and_a_fallback(self, client):
        """Each card offers a WebP source and keeps the original in the img tag."""
        data = client.get('/').data.decode('utf-8')
        assert 'type="image/webp"' in data
        assert '/static/images/cards/thumbnail_for_odyssey-400w.webp' in data
        assert 'src="/static/images/thumbnail_for_odyssey.png"' in data


class TestPageBands:
    """Every inner page opens on an ink band with its own dimmed pattern (T16)."""

    PAGES = {
        '/bio': ('page-bio', 'pattern-bio'),
        '/portfolio': ('page-portfolio', 'pattern-portfolio'),
        '/projects': ('page-projects', 'pattern-projects'),
        '/contact': ('page-contact', 'pattern-contact'),
    }

    def test_each_page_declares_its_body_class(self, client):
        """The scoped CSS needs a body class on every page, not just the home page."""
        for route, (body_class, _) in self.PAGES.items():
            html = client.get(route).data.decode('utf-8')
            assert f'<body class="{body_class}">' in html, route

    def test_each_page_renders_a_band_and_lede(self, client):
        """The band carries the page title and the subtitle comes from metadata."""
        for route in self.PAGES:
            html = client.get(route).data.decode('utf-8')
            assert 'class="page-band"' in html, route
            assert 'class="band-lede"' in html, route

    def test_band_patterns_ship_as_webp_with_a_fallback(self, app):
        """Each band pattern is a webp plus a jpg, and the stylesheet points at both."""
        css = (Path(app.static_folder) / 'css' / 'style.css').read_text()
        backgrounds = Path(app.static_folder) / 'images' / 'backgrounds'
        for _, pattern in self.PAGES.values():
            assert (backgrounds / f'{pattern}.webp').exists(), pattern
            assert (backgrounds / f'{pattern}.jpg').exists(), pattern
            assert f'{pattern}.webp' in css and f'{pattern}.jpg' in css, pattern

    def test_patterns_are_dark_enough_for_the_copy(self, app):
        """Measured mean luminance stays near-black, so cream text keeps its contrast."""
        from PIL import Image

        backgrounds = Path(app.static_folder) / 'images' / 'backgrounds'
        for _, pattern in self.PAGES.values():
            with Image.open(backgrounds / f'{pattern}.webp') as im:
                raw = im.convert('RGB').resize((60, 20)).tobytes()
            mean = sum(raw) / len(raw)
            assert mean < 60, f'{pattern} averages {mean:.0f}/255, too bright for chalk text'

    def test_home_keeps_the_two_bands_it_had(self, app):
        """The home page keeps the hero frame strip and the eye divider."""
        css = (Path(app.static_folder) / 'css' / 'style.css').read_text()
        assert 'hero-frame-strip.webp' in css
        assert 'eye-divider-strip.webp' in css


class TestRetiredBranding:
    """The site stopped calling the catalogue "the Corkyverse" (retired 2026-12-07)."""

    FILES = ('content.json', 'metadata.json')

    def test_no_published_copy_uses_the_retired_name(self):
        for name in self.FILES:
            text = (Path(__file__).parent.parent / name).read_text().lower()
            assert 'corkyverse' not in text, name

    def test_the_music_page_reads_cleanly(self, client):
        html = client.get('/music').data.decode('utf-8')
        assert 'Corkyverse' not in html
        assert 'Owl Movement' in html


class TestPageTitle:
    """The brand appears once in every <title>; metadata titles stay verbatim (T23)."""

    ROUTES = ('/', '/bio', '/portfolio', '/projects', '/contact', '/music')

    def title(self, client, route):
        import re

        html = client.get(route).data.decode('utf-8')
        return re.search(r'<title>([^<]*)</title>', html).group(1)

    def test_brand_appears_exactly_once(self, client):
        for route in self.ROUTES:
            title = self.title(client, route)
            assert title.count('Corey Pellizzi') == 1, (route, title)

    def test_suffix_is_added_only_when_missing(self, client):
        # metadata already names the brand here, so it is used verbatim
        assert self.title(client, '/contact') == 'Contact - Get In Touch With Corey Pellizzi'
        # this one does not, so the template appends it
        assert self.title(client, '/portfolio').endswith(' - Corey Pellizzi')

    def test_no_doubled_separator(self, client):
        for route in self.ROUTES:
            assert ' - Corey Pellizzi - Corey Pellizzi' not in self.title(client, route), route


class TestMusicPage:
    """The music page, its backdrop and the three links that lead to it (T22)."""

    def test_route_renders(self, client):
        response = client.get('/music')
        assert response.status_code == 200
        html = response.data.decode('utf-8')
        assert '<body class="page-music">' in html
        assert 'class="page-band"' in html
        assert 'Music - Owl Movement' in html

    def test_platforms_and_releases_come_from_json(self, client):
        html = client.get('/music').data.decode('utf-8')
        music = CONTENT['music']
        for platform in music['platforms']:
            assert platform['url'] in html
        for release in music['releases']:
            assert release['title'] in html

    def test_three_surfaces_link_to_the_page(self, client):
        assert 'href="/music"' in client.get('/').data.decode('utf-8')
        assert 'href="/music"' in client.get('/bio').data.decode('utf-8')
        assert 'href="/music"' in client.get('/portfolio').data.decode('utf-8')

    def test_internal_link_does_not_open_a_new_tab(self, client):
        html = client.get('/').data.decode('utf-8')
        start = html.index('href="/music"')
        assert 'target="_blank"' not in html[start:start + 80]

    def test_metadata_is_complete(self):
        meta = json.loads((Path(__file__).parent.parent / 'metadata.json').read_text())['music']
        for key in ('title', 'description', 'og_title', 'og_image', 'canonical'):
            assert meta.get(key), key
        assert meta['canonical'] == 'https://coreypellizzi.com/music'

    def test_pattern_ships_in_three_formats(self, app):
        css = (Path(app.static_folder) / 'css' / 'style.css').read_text()
        backgrounds = Path(app.static_folder) / 'images' / 'backgrounds'
        for ext in ('avif', 'webp', 'jpg'):
            assert (backgrounds / f'pattern-music.{ext}').exists(), ext
        assert '.page-music' in css
        assert 'pattern-music.avif") type("image/avif")' in css

    def test_pattern_is_dark_enough_for_the_copy(self, app):
        from PIL import Image

        path = Path(app.static_folder) / 'images' / 'backgrounds' / 'pattern-music.webp'
        with Image.open(path) as im:
            raw = im.convert('RGB').resize((60, 20)).tobytes()
        assert sum(raw) / len(raw) < 60

    def test_export_route_is_listed(self):
        source = (Path(__file__).parent.parent / 'generate_static.py').read_text()
        assert "'/music': 'music.html'" in source

    def test_navigation_and_sitemap_include_it(self, client):
        """A new page nobody can reach is not shipped."""
        for route in ('/', '/bio', '/portfolio', '/projects', '/contact', '/music'):
            assert 'href="/music"' in client.get(route).data.decode('utf-8'), route
        sitemap = client.get('/sitemap.xml').data.decode('utf-8')
        assert 'https://coreypellizzi.com/music' in sitemap


class TestCachePurge:
    """A deploy drops the Cloudflare edge cache through a Netlify build plugin (T21)."""

    ROOT = Path(__file__).parent.parent

    def test_netlify_config_loads_the_local_plugin(self):
        config = (self.ROOT / 'netlify.toml').read_text()
        assert '[[plugins]]' in config
        assert '/plugins/purge-edge-cache' in config

    def test_plugin_files_exist(self):
        plugin = self.ROOT / 'plugins' / 'purge-edge-cache'
        for name in ('index.js', 'manifest.yml', 'package.json'):
            assert (plugin / name).exists(), name

    def test_plugin_purges_only_after_success(self):
        source = (self.ROOT / 'plugins' / 'purge-edge-cache' / 'index.js').read_text()
        assert 'export async function onSuccess' in source
        assert 'purge_everything' in source
        # a failed purge must not fail an already-published deploy
        assert 'catch' in source

    def test_plugin_skips_without_credentials(self):
        source = (self.ROOT / 'plugins' / 'purge-edge-cache' / 'index.js').read_text()
        assert 'if (!token())' in source

    def test_manual_purge_tool_builds_the_right_payload(self, monkeypatch):
        """Purge everything by default, or exactly the URLs it is handed."""
        import sys

        sys.path.insert(0, str(self.ROOT))
        from tools import purge_cache

        sent = {}

        def fake_request(method, path, payload=None):
            sent.update(method=method, path=path, payload=payload)
            return {'success': True}

        monkeypatch.setattr(purge_cache, 'request', fake_request)
        monkeypatch.setattr(purge_cache, 'zone_id', lambda: 'zone123')

        purge_cache.purge()
        assert sent['payload'] == {'purge_everything': True}
        assert sent['path'] == '/zones/zone123/purge_cache'

        purge_cache.purge(['https://coreypellizzi.com/static/css/style.css'])
        assert sent['payload'] == {'files': ['https://coreypellizzi.com/static/css/style.css']}

    def test_env_example_documents_the_new_variables(self):
        example = (self.ROOT / '.env.example').read_text()
        assert 'CLOUDFLARE_ZONE_ID=' in example
        assert 'CLOUDFLARE_PURGE_TOKEN' in example


class TestDesignSystem:
    """One palette, one type scale, one card treatment, and modern image formats (T20)."""

    def css(self, app):
        return (Path(app.static_folder) / 'css' / 'style.css').read_text()

    def test_no_colour_outside_the_token_block(self, app):
        """Every colour is a token or a token's alpha, so a restyle stays one edit."""
        import re

        css = self.css(app)
        root = re.search(r':root \{[^}]*\}', css).group(0)
        assert re.findall(r'#[0-9a-fA-F]{3,8}\b', css.replace(root, '')) == []
        allowed = {'20, 15, 29', '231, 162, 53', '233, 211, 176'}
        for rgb in re.findall(r'rgba\(([^,]+,[^,]+,[^,]+),', css.replace(root, '')):
            assert rgb in allowed, rgb

    def test_type_scale_stays_short(self, app):
        """Twelve steps, all from one scale, instead of twenty-one ad-hoc sizes."""
        import re

        sizes = {float(m) for m in re.findall(r'font-size:\s*([\d.]+)rem', self.css(app))}
        assert sizes <= {0.72, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.5, 2.0, 2.4, 3.4, 4.6}
        assert len(sizes) <= 12

    def test_every_background_ships_avif_webp_and_jpg(self, app):
        """AVIF first, webp second, jpg last; all three exist on disk."""
        css = self.css(app)
        backgrounds = Path(app.static_folder) / 'images' / 'backgrounds'
        for name in ('hero-frame-strip', 'eye-divider-strip', 'pattern-bio', 'pattern-portfolio',
                     'pattern-projects', 'pattern-contact', 'divider-frames', 'divider-branch'):
            for ext in ('avif', 'webp', 'jpg'):
                assert (backgrounds / f'{name}.{ext}').exists(), (name, ext)
            assert f'{name}.avif") type("image/avif")' in css, name

    def test_avif_is_smaller_than_webp(self, app):
        """The point of the extra format: less payload."""
        backgrounds = Path(app.static_folder) / 'images' / 'backgrounds'
        for name in ('pattern-bio', 'pattern-contact', 'divider-branch'):
            avif = (backgrounds / f'{name}.avif').stat().st_size
            webp = (backgrounds / f'{name}.webp').stat().st_size
            assert avif < webp, name

    def test_divider_sits_between_content_on_the_long_pages(self, client):
        """Portfolio and projects split their content with a full-bleed band."""
        portfolio = client.get('/portfolio').data.decode('utf-8')
        projects = client.get('/projects').data.decode('utf-8')
        assert 'page-divider page-divider--frames' in portfolio
        assert 'page-divider page-divider--branch' in projects
        assert 'page-divider' not in client.get('/bio').data.decode('utf-8')

    def test_bleed_cannot_scroll_sideways(self, app):
        """The divider spans 100vw, so the body has to clip the overflow."""
        assert 'overflow-x: clip' in self.css(app)


class TestSpotify:
    """The artist page is reachable from the footer, the contact page and the music project."""

    URL = 'open.spotify.com/intl-de/artist/367DsRThjCifIkh8BN3y0j'

    def test_footer_carries_spotify_on_every_page(self, client):
        for route in ('/', '/bio', '/portfolio', '/projects', '/contact'):
            assert self.URL in client.get(route).data.decode('utf-8'), route

    def test_contact_page_lists_spotify_under_more_platforms(self, client):
        html = client.get('/contact').data.decode('utf-8')
        assert html.count(self.URL) == 2
        assert 'Spotify: Owl Movement' in html

    def test_original_music_project_links_to_spotify(self, client):
        html = client.get('/projects').data.decode('utf-8')
        assert 'Owl Movement Spotify' in html


class TestIcons:
    """Brand marks are vendored, mapped from the URL host, and rendered inline."""

    def test_url_mapping(self):
        from app.icons import icon_for_url

        assert icon_for_url('https://open.spotify.com/intl-de/artist/x') == 'spotify'
        assert icon_for_url('https://www.youtube.com/coreyowl') == 'youtube'
        assert icon_for_url('https://ko-fi.com/corky') == 'kofi'
        assert icon_for_url('https://corkstore.myspreadshop.com/') == 'spreadshirt'
        assert icon_for_url('https://openmicodyssey.com/') is None
        assert icon_for_url(None) is None

    def test_every_mark_has_path_data(self):
        from app.icons import ICONS

        for name, path in ICONS.items():
            assert len(path) > 40, name
            assert path.startswith('M'), name

    def test_header_links_instagram_with_a_mark(self, client):
        html = client.get('/bio').data.decode('utf-8')
        assert 'aria-label="Instagram"' in html
        assert 'href="https://instagram.com/owlmovement"' in html

    def test_footer_marks_match_the_social_links(self, client):
        from app.icons import ICONS, icon_for_url

        html = client.get('/').data.decode('utf-8')
        social = CONTENT['social_media']
        mapped = [icon_for_url(url) for url in social.values()]
        assert all(mapped), 'every social link needs a mark'
        assert set(mapped) <= set(ICONS)
        # one header mark plus one per social link
        assert html.count('<svg class="icon"') == 1 + len(social)

    def test_contact_rows_carry_marks(self, client):
        html = client.get('/contact').data.decode('utf-8')
        # nine footer marks plus one per contact link group entry
        links = sum(len(group['links']) for group in CONTENT['contact_links'])
        assert html.count('<svg class="icon"') == 9 + links

    def test_error_pages_still_render_the_nav(self, client):
        html = client.get('/does-not-exist').data.decode('utf-8')
        assert 'aria-label="Instagram"' in html
        assert '<svg class="icon"' in html


class TestPageContent:
    """Test suite for page content rendering."""

    def test_index_has_featured_projects(self, client):
        """Test that index page displays featured projects."""
        response = client.get('/')
        assert response.status_code == 200
        data = response.data.decode('utf-8')

        # Check for content sections
        assert 'featured' in data.lower() or 'project' in data.lower()

    def test_portfolio_has_items(self, client):
        """Test that portfolio page displays portfolio items."""
        response = client.get('/portfolio')
        assert response.status_code == 200
        data = response.data.decode('utf-8')

        # Check for portfolio-related content
        assert 'portfolio' in data.lower() or 'item' in data.lower()

    def test_projects_has_project_details(self, client):
        """Test that projects page displays project details."""
        response = client.get('/projects')
        assert response.status_code == 200
        data = response.data.decode('utf-8')

        # Check for project-related content
        assert 'Comedy Stains' in data or 'project' in data.lower()

    def test_projects_featured_section_precedes_project_list(self, client):
        """Test that featured projects render before the full project list."""
        response = client.get('/projects')
        assert response.status_code == 200
        data = response.data.decode('utf-8')

        featured_index = data.find('featured-projects-section')
        project_list_index = data.find('projects-list')

        assert featured_index != -1
        assert project_list_index != -1
        assert featured_index < project_list_index

    def test_bio_has_biography_content(self, client):
        """Test that bio page has biography content."""
        response = client.get('/bio')
        assert response.status_code == 200
        data = response.data.decode('utf-8')

        # Check for biography-related content
        assert 'bio' in data.lower() or 'about' in data.lower() or 'journey' in data.lower()

    def test_contact_lists_social_links(self, client):
        """The contact page sends visitors to every contact link and renders no form."""
        response = client.get('/contact')
        assert response.status_code == 200
        data = response.data.decode('utf-8')

        assert '<form' not in data.lower()
        for url in CONTACT_URLS:
            assert url in data
        assert data.count('target="_blank"') >= len(CONTACT_URLS)


class TestNavigation:
    """Test suite for navigation and links."""

    def test_navigation_present(self, client):
        """Test that navigation is present on all pages."""
        for route in ['/', '/bio', '/portfolio', '/projects', '/contact']:
            response = client.get(route)
            assert response.status_code == 200
            data = response.data.decode('utf-8')

            # Check for navigation elements
            assert 'nav' in data.lower() or 'href=' in data

    def test_footer_present(self, client):
        """Test that footer is present on all pages."""
        for route in ['/', '/bio', '/portfolio', '/projects', '/contact']:
            response = client.get(route)
            assert response.status_code == 200
            data = response.data.decode('utf-8')

            # Check for footer elements
            assert 'footer' in data.lower() or 'social' in data.lower()

    def test_social_media_links(self, client):
        """Test that social media links are present."""
        response = client.get('/')
        assert response.status_code == 200
        data = response.data.decode('utf-8')

        # Check for social media links
        assert 'instagram' in data.lower(
        ) or 'twitter' in data.lower() or 'facebook' in data.lower()


class TestHTML:
    """Test suite for HTML validity and structure."""

    def test_html_doctype(self, client):
        """Test that pages have correct HTML doctype."""
        for route in ['/', '/bio', '/portfolio', '/projects', '/contact']:
            response = client.get(route)
            assert response.status_code == 200
            data = response.data.decode('utf-8')

            assert '<!DOCTYPE html>' in data or '<!doctype html>' in data

    def test_html_structure(self, client):
        """Test that pages have proper HTML structure."""
        for route in ['/', '/bio', '/portfolio', '/projects', '/contact']:
            response = client.get(route)
            assert response.status_code == 200
            data = response.data.decode('utf-8')

            # Check for basic HTML structure
            assert '<html' in data
            assert '<head>' in data
            assert '<body' in data          # pages may carry a body class
            assert '<title>' in data

    def test_css_stylesheet_linked(self, client):
        """Test that CSS stylesheet is linked."""
        response = client.get('/')
        assert response.status_code == 200
        data = response.data.decode('utf-8')

        assert 'style.css' in data or 'stylesheet' in data.lower()

    def test_javascript_linked(self, client):
        """Test that JavaScript is linked."""
        response = client.get('/')
        assert response.status_code == 200
        data = response.data.decode('utf-8')

        assert 'main.js' in data or '<script' in data


class TestIcons:
    """The icon links every page carries, and the files behind them."""

    ROUTES = ['/', '/bio', '/portfolio', '/projects', '/contact']
    ICONS = ['favicon.ico', 'favicon-256.png', 'apple-touch-icon.png']

    def test_every_page_links_the_icons(self, client):
        """Each route references the ico, the 256 px png and the apple-touch-icon."""
        for route in self.ROUTES:
            response = client.get(route)
            assert response.status_code == 200
            data = response.data.decode('utf-8')

            for icon in self.ICONS:
                assert f'images/{icon}' in data, f'{route} does not link {icon}'
            # favicon.ico and favicon-256.png both declare rel="icon".
            assert data.count('rel="icon"') == 2, f'{route} has an unexpected number of icon links'

    def test_icon_files_exist_and_the_ico_is_well_formed(self, app):
        """The referenced files are on disk, and the .ico starts with its 4-byte header."""
        images = Path(app.static_folder) / 'images'
        for icon in self.ICONS:
            path = images / icon
            assert path.is_file(), f'{icon} is missing from {images}'
            assert path.stat().st_size > 0

        assert (images / 'favicon.ico').read_bytes()[:4] == b'\x00\x00\x01\x00'


class TestLogo:
    """The navbar brand: the owl mark plus the site name as text."""

    ROUTES = ['/', '/bio', '/portfolio', '/projects', '/contact']

    def test_nav_shows_the_owl_mark_and_the_name(self, client, app):
        """Every page renders the mark, the visible name, and no reference to the old logo."""
        images = Path(app.static_folder) / 'images'
        assert (images / 'owl-mark.svg').is_file()

        for route in self.ROUTES:
            data = client.get(route).data.decode('utf-8')
            assert 'images/owl-mark.svg' in data, f'{route} does not render the owl mark'
            assert 'Corey Pellizzi' in data, f'{route} lost the brand name'
            assert 'logo.svg' not in data, f'{route} still references the retired logo.svg'


class TestResponseHeaders:
    """Test suite for response headers and content type."""

    def test_content_type_html(self, client):
        """Test that responses have correct content type."""
        for route in ['/', '/bio', '/portfolio', '/projects', '/contact']:
            response = client.get(route)
            assert response.status_code == 200
            assert 'text/html' in response.content_type

    def test_response_charset(self, client):
        """Test that responses have character set."""
        response = client.get('/')
        assert response.status_code == 200
        # Charset is usually present in content-type header
        assert response.content_type is not None


