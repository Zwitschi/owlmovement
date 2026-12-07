# Owlmovement website

This is the repository for the Owlmovement website.

## Overview

- [Owlmovement website](#owlmovement-website)
  - [Overview](#overview)
  - [Documentation](#documentation)
  - [Flask Application](#flask-application)
    - [Project Structure](#project-structure)
    - [Configuration](#configuration)
    - [Routes](#routes)
    - [Running the Application](#running-the-application)
    - [Data Management](#data-management)
      - [content.json Structure](#contentjson-structure)
        - [1. **featured_projects**](#1-featured_projects)
        - [2. **portfolio_items**](#2-portfolio_items)
        - [3. **projects**](#3-projects)
        - [4. **social_media**](#4-social_media)
        - [5. **contact_links**](#5-contact_links)
        - [6. **bio**](#6-bio)
      - [metadata.json Structure](#metadatajson-structure)
      - [Editing content.json and metadata.json](#editing-contentjson-and-metadatajson)
    - [Static Assets](#static-assets)
  - [Templating](#templating)
    - [Template Structure](#template-structure)
    - [Template Variables](#template-variables)
    - [Usage](#usage)

## Documentation

See the [documentation index](docs/README.md) for an overview of the focused guides in `docs/`.

## Flask Application

The website is built using **Flask**, a lightweight Python web framework. The application serves dynamic content and handles routing.

### Project Structure

```text
owlmovement/
├── app/
│   ├── __init__.py         # Flask application factory
│   ├── templates/          # Jinja2 HTML templates
│   │   ├── _base.html      # Base template
│   │   ├── index.html      # Home page
│   │   ├── bio.html        # Biography page
│   │   ├── portfolio.html  # Portfolio page
│   │   ├── projects.html   # Projects page
│   │   └── contact.html    # Contact page
│   └── static/             # Static assets
│       ├── css/
│       │   └── style.css   # Main stylesheet
│       ├── js/
│       │   └── main.js     # Main JavaScript
│       └── images/         # Image assets
├── docs/                  # Focused project documentation
│   └── README.md          # Documentation index
├── app.py                  # Application entry point
├── config.py               # Configuration settings
├── content.json            # Dynamic content data
├── metadata.json           # Page metadata
├── netlify.toml            # Netlify deployment configuration
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

### Configuration

**config.py** defines three configuration classes:

- `DevelopmentConfig` - Debug mode enabled for development
- `TestingConfig` - Testing mode with debug enabled
- `ProductionConfig` - Production mode with debugging disabled

`create_app()` currently loads the base `Config` class. Although development, testing, and production
configuration classes are defined in `config.py`, the application entry point does not select among
them based on `FLASK_ENV`.

### Routes

The Flask application provides the following routes:

| Route        | Method    | Description        |
| ------------ | --------- | ------------------ |
| `/`          | GET       | Home page          |
| `/bio`       | GET       | Biography page     |
| `/portfolio` | GET       | Portfolio showcase |
| `/projects`  | GET       | Projects details   |
| `/contact`   | GET       | Contact and support links |

There is no contact form. A visitor reaches Corey through the links listed on `/contact`, which come from
`contact_links` in `content.json` (social profiles, shop, Ko-fi and similar). The route answers `GET` only, so a
`POST` to it returns `405`, and nothing on the site pretends to deliver a message.

### Running the Application

1. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

2. **Run the development server:**

   ```bash
   python app.py
   ```

3. **Access the application:**
   Open `http://localhost:5000` in your web browser

### Data Management

All dynamic content (projects, portfolio items, social links) is stored in **content.json** for easy management without modifying code. Page metadata (SEO tags) is stored separately in **metadata.json**. The Flask application loads both JSON files at startup.

#### content.json Structure

The `content.json` file contains six main sections:

##### 1. **featured_projects**

Projects highlighted on the home and projects pages. Each project includes:

```json
{
  "title": "Project Name",
  "description": "Brief description of the project",
  "image": "/static/images/project-image.jpg",
  "link": "https://external-link.com"
}
```

##### 2. **portfolio_items**

Portfolio gallery items with multi-category support. Each item includes:

```json
{
  "title": "Portfolio Item Name",
  "categories": ["music", "video"],
  "description": "Item description",
  "image": "/static/images/portfolio-image.jpg",
  "link": "https://external-link.com"
}
```

**Available categories:** `comedy`, `music`, `video`, `podcast`

##### 3. **projects**

Detailed project pages with multiple links. Each project includes:

```json
{
  "title": "Project Name",
  "type": "Project Type (e.g., Podcast, Show, Music Production)",
  "description": "Detailed project description",
  "image": "/static/images/project-image.jpg",
  "links": {
    "Link Label": "https://external-link.com",
    "Another Link": "https://another-link.com"
  }
}
```

##### 4. **social_media**

Social media links displayed in footer and contact page:

```json
{
  "platform_name": "https://platform-url.com/profile"
}
```

##### 5. **contact_links**

Grouped contact and support links shown on the contact page.

##### 6. **bio**

Biography text, image details, and expertise items shown on the biography page.

#### metadata.json Structure

Page metadata (SEO tags) for each route is stored in a separate **metadata.json** file. This keeps content and metadata organized for better SEO management.

The `metadata.json` file contains an entry for each page with the following structure:

```json
{
  "page_name": {
    "title": "Page Title",
    "description": "Page description for meta tags",
    "keywords": "keyword1, keyword2, keyword3",
    "og_title": "OpenGraph title",
    "og_description": "OpenGraph description",
    "og_image": "https://image-url.com/image.jpg",
    "og_url": "https://page-url.com",
    "twitter_card": "summary_large_image",
    "twitter_creator": "@twitter_handle",
    "canonical": "https://canonical-url.com"
  }
}
```

**Page names:** `index`, `bio`, `portfolio`, `projects`, `contact`

#### Editing content.json and metadata.json

To add or update content:

1. For content (projects, portfolio, social links): Open `content.json` in your text editor
2. For metadata (SEO tags): Open `metadata.json` in your text editor
3. Locate the relevant section and add or modify entries following the structures documented above
4. Restart the Flask application for changes to take effect
5. Run `python generate_static.py` to update the static site

**Note:** Ensure the JSON files are valid by checking syntax (balanced braces, proper quotes, commas)

### Static Assets

**CSS** (`app/static/css/style.css`)

- Responsive design with mobile-first approach
- Nine colour tokens in `:root`, measured from `assets/source/owlmovement.svg`; no other hex value appears in the
  stylesheet, and the type scale is twelve fixed steps
- Flexbox and CSS Grid for layouts
- Smooth transitions and animations

**Page bands and patterns**

Every page opens on an ink band (`.page-band`) carrying the page title and a short lede. Each inner page sets its
own dimmed pattern through `--band-image`, and a gradient scrim over it keeps the chalk and paper text above 5:1
contrast. The home page additionally runs the feather frame strip above the hero and the eye divider between
sections, and `/portfolio` and `/projects` split their content with a full-bleed divider band.

Every background ships as AVIF, WebP and JPEG and is offered through `image-set()` in that order, so a browser
that takes AVIF transfers roughly a third less than the WebP. Patterns are generated locally; prompts, seeds and
the export settings are in `assets/source/backgrounds/prompts.json`.

**JavaScript** (`app/static/js/main.js`)

- Portfolio filter functionality
- Smooth scroll navigation
- Event handling and DOM manipulation

## Templating

The website uses **Jinja2 templates** to create dynamic HTML pages. The templating system is organized hierarchically with a base template that all pages inherit from.

### Template Structure

**Base Template** (`app/templates/_base.html`)

- Contains the overall HTML structure (DOCTYPE, head, body)
- Defines the navigation bar with links to all pages
- Provides the footer with social media links
- Uses `{% block content %}` to allow child templates to inject page-specific content
- Automatically includes CSS and JavaScript resources

**Child Templates**
Each page extends the base template and provides its own content:

1. **index.html** - Home/landing page
   - Hero section with call-to-action buttons
   - Featured projects grid
   - Collaboration call-to-action section

2. **bio.html** - Biography page
   - Personal biography section
   - Expertise list
   - Recent projects overview

3. **portfolio.html** - Portfolio showcase
   - Portfolio items grid with filtering
   - Category filters (All, Comedy, Music, Video, Podcast)
   - Hover effects to view projects

4. **projects.html** - Projects details
   - Detailed project descriptions
   - Links to external platforms
   - Featured shows and collaborations section

5. **contact.html** - Contact page
   - Grouped social, platform and support links from `contact_links`
   - No form: the application does not accept messages

### Template Variables

Templates have access to the following variables passed from Flask routes:

- `title` - Page title for the HTML head tag
- `meta` - Page-specific metadata from `metadata.json`
- `bio` - Biography content for the bio page
- `contact_links` - Grouped contact and support links
- `featured_projects` - List of featured project objects
- `portfolio_items` - List of portfolio items with filtering metadata
- `projects` - List of detailed project information
- `social_media` - Dictionary of social media platform URLs

### Usage

To create a new page:

1. Create a new `.html` file in `app/templates/`
2. Start with: `{% extends "_base.html" %}`
3. Define content block: `{% block content %} ... {% endblock %}`
4. Create a Flask route to render the template
5. Pass required variables from the route

Example:

```jinja2
{% extends "_base.html" %}

{% block content %}
<section class="page-section">
    <div class="container">
        <h1>{{ page_title }}</h1>
        <!-- Your content here -->
    </div>
</section>
{% endblock %}
```
