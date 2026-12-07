"""
Flask application package.
"""
import json
from pathlib import Path
from flask import Flask, current_app, render_template, url_for

from .icons import ICONS, icon_for_url
from config import Config


def load_content():
    """Load content data from content.json"""
    content_file = Path(__file__).parent.parent / 'content.json'
    with open(content_file, 'r') as f:
        data = json.load(f)
    return (
        data['featured_projects'],
        data['portfolio_items'],
        data['projects'],
        data['social_media'],
        data['bio'],
        data['contact_links'],
        data['music'],
    )


def load_metadata():
    """Load page metadata from metadata.json"""
    metadata_file = Path(__file__).parent.parent / 'metadata.json'
    with open(metadata_file, 'r') as f:
        return json.load(f)


def card_webp(url):
    """srcset for the WebP variants of a content image, or '' when none exist.

    `tools/make_card_images.py` writes `images/cards/<stem>-<width>w.webp` for stills and
    `images/cards/<stem>.webp` for animations. Templates degrade to the original file.
    """
    if not url or not url.startswith('/static/'):
        return ''
    stem = Path(url).stem
    cards = Path(current_app.static_folder) / 'images' / 'cards'
    variants = sorted(cards.glob(f'{stem}-*w.webp'))
    if variants:
        return ', '.join(
            f"{url_for('static', filename=f'images/cards/{v.name}')} "
            f"{v.stem.rsplit('-', 1)[-1].rstrip('w')}w"
            for v in variants
        )
    if (cards / f'{stem}.webp').exists():
        return url_for('static', filename=f'images/cards/{stem}.webp')
    return ''


def create_app():
    """Application factory"""
    app = Flask(__name__, template_folder='templates',
                static_folder='static')
    app.config.from_object(Config)
    app.template_filter('card_webp')(card_webp)

    # globals, not a context processor: an imported macro does not inherit the context
    app.jinja_env.globals.update(icons=ICONS, icon_for_url=icon_for_url)

    # Load content data from JSON files
    (FEATURED_PROJECTS,
     PORTFOLIO_ITEMS,
     PROJECTS,
     SOCIAL_MEDIA,
     BIO,
     CONTACT_LINKS,
     MUSIC) = load_content()

    PAGE_METADATA = load_metadata()

    # Routes
    @app.route('/')
    def index():
        """Home page"""
        meta = PAGE_METADATA.get('index', {})
        return render_template('index.html',
                               title=meta.get('title', 'Home'),
                               meta=meta,
                               featured_projects=FEATURED_PROJECTS,
                               social_media=SOCIAL_MEDIA)

    @app.route('/bio')
    def bio():
        """Biography page"""
        meta = PAGE_METADATA.get('bio', {})
        return render_template('bio.html',
                               title=meta.get('title', 'About'),
                               meta=meta,
                               bio=BIO,
                               featured_projects=FEATURED_PROJECTS,
                               social_media=SOCIAL_MEDIA)

    @app.route('/portfolio')
    def portfolio():
        """Portfolio page"""
        meta = PAGE_METADATA.get('portfolio', {})
        return render_template('portfolio.html',
                               title=meta.get('title', 'Portfolio'),
                               meta=meta,
                               portfolio_items=PORTFOLIO_ITEMS,
                               social_media=SOCIAL_MEDIA)

    @app.route('/projects')
    def projects():
        """Projects page"""
        meta = PAGE_METADATA.get('projects', {})
        return render_template('projects.html',
                               title=meta.get('title', 'Projects'),
                               meta=meta,
                               projects=PROJECTS,
                               featured_projects=FEATURED_PROJECTS,
                               social_media=SOCIAL_MEDIA)

    @app.route('/contact')
    def contact():
        """Contact page. Visitors reach out through the links on the page; there is no form."""
        meta = PAGE_METADATA.get('contact', {})
        return render_template('contact.html',
                               title=meta.get('title', 'Contact'),
                               meta=meta,
                               contact_links=CONTACT_LINKS,
                               social_media=SOCIAL_MEDIA)

    @app.route('/music')
    def music():
        """Music page: where to listen, and the releases behind it."""
        meta = PAGE_METADATA.get('music', {})
        return render_template('music.html',
                               title=meta.get('title', 'Music'),
                               meta=meta,
                               music=MUSIC,
                               social_media=SOCIAL_MEDIA)

    @app.route('/robots.txt')
    def robots_txt():
        """Serve robots.txt"""
        return "User-agent: *\nAllow: /", 200, {'Content-Type': 'text/plain'}

    @app.route('/sitemap.xml')
    def sitemap_xml():
        """Serve sitemap.xml of all pages and images"""
        base_url = "https://coreypellizzi.com"
        pages = ['/', '/bio', '/portfolio', '/music', '/projects', '/contact']
        images = []
        for project in FEATURED_PROJECTS + PORTFOLIO_ITEMS + PROJECTS:
            if 'image' in project:
                images.append(project['image'])
        xml_header = '<?xml version="1.0" encoding="UTF-8"?>\n'
        urlset_open = '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        urlset_close = '</urlset>'
        url_entries = ''
        for page in pages:
            url_entries += f'  <url>\n    <loc>{base_url}{page}</loc>\n  </url>\n'
        for image in images:
            url_entries += f'  <url>\n    <loc>{base_url}{image}</loc>\n  </url>\n'
        sitemap = xml_header + urlset_open + url_entries + urlset_close
        return sitemap, 200, {'Content-Type': 'application/xml'}

    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 errors"""
        return render_template('404.html', social_media=SOCIAL_MEDIA), 404

    @app.errorhandler(500)
    def server_error(error):
        """Handle 500 errors"""
        return render_template('500.html', social_media=SOCIAL_MEDIA), 500

    return app
