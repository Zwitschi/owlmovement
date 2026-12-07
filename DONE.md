# DONE

This file contains all completed tasks for the project, moved here from the [TODO.md](TODO.md) file for record-keeping and reference.

## Source discovery

- [x] Crawl the page `https://owlmovement.wixsite.com/coreycomedy` and all internal links to discover all sources of content (HTML elements, text, images, videos, etc.) that are used on the website.
- [x] Compile a list of all discovered pages and their content, including the URLs of all images and videos.
- [x] Update the README.md file with a new section outlining the target content, documenting the list of discovered pages and their content, including the URLs of all images and videos.

## Templating and Flask application

- [x] Create a jinja2 HTML single-page template for Corey Pellizzi, a comedian, producer, musician, director and writer. The template should include sections for a biography, a portfolio of work, and contact information.
- [x] Document templating in the README.md file, including the structure of the template and how it can be used to create pages for the discovered content.
- [x] Scaffold a flask application that will serve the discovered content on a new website.
- [x] Document the flask application in the README.md file, including the structure of the application.

## Content population

- [x] Create pages from the discovered content using the jinja2 HTML template, ensuring that all images and videos are properly embedded and displayed on the pages.
- [x] Update the README.md file and include a section on the process of creating the pages from the discovered content, including any challenges faced and how they were overcome.
- [x] Download all images from the discovered content and store them in a local directory within the flask application, ensuring that all images are properly linked and displayed on the pages.
- [x] Ensure all images in template and `app/__init__.py` are updated to point to the local directory where the images are stored.

## Metadata and SEO

- [x] combine all static content data from the template pages into `__init__.py` to create a metadata structure that can be used for SEO purposes.
- [x] use the template `meta` variable to populate specific metadata for each page, such as the title, description, and keywords, as well as open graph tags for social media sharing.
- [x] Document the metadata and SEO process in the README.md file, including how the metadata structure is created and how it is used to populate the metadata for each page.

## Testing

- [x] Test the flask application with `pytest` to ensure that all pages are correctly rendered and that all images and videos are properly embedded and displayed on the pages.
- [x] Document the testing process in the README.md file.

## Static HTML generation

- [x] Create a script that generates static HTML pages from the flask application.
- [x] Test the script to ensure that it correctly generates static HTML pages from the flask application, and that all images and videos are properly embedded and displayed on the pages.
- [x] Document the static HTML generation process in the README.md file.

## SVG Logo Creation

- [x] Create an SVG Logo for Corey Pellizzi that can be used across the website and social media platforms. Do not make it an owl. Use these colors from the CSS:
  - Primary Color: #FF6B35
  - Secondary Color: #004E89
  - Accent Color: #F7B801
- [x] Ensure the logo is scalable and maintains quality across different screen sizes and resolutions, especially in small for favicon and website logo use.
- [x] Ensure the logo is used as header logo on the website and as a favicon, and that it is properly linked and displayed on all pages.
- [x] Use the logo in the open graph tags for social media sharing to ensure consistent branding across platforms.

## SVG Logo Revision - Geometric C + Eye

- [x] Redesign logo.svg featuring a large block letter C and an eye inside it.
- [x] Redesign favicon.svg to match the same C + eye geometric identity and remain legible at small sizes.
- [x] Remove decorative underline under the name in logo.svg. Full name "Corey Pellizzi" in clean white bold font.
- [x] Ensure good visibility over a blue to orange gradient background (white text + drop shadow, dark badge).
- [x] Maximize header logo visual size and optimize space usage in navbar via CSS/template adjustments.

## Projects

- [x] Update projects.html to use dynamic project data from app/**init**.py instead of hardcoded HTML, use FEATURED_PROJECTS variable to highlight recent projects on the projects page.
- [x] Update bio.html to list recent projects from the same FEATURED_PROJECTS variable, with links to project pages or external sites where applicable. Remove outdated project mentions and ensure consistency across pages.
- [x] Remove "blog" category from projects.html and app/**init**.py, as there are no current blog projects. Focus on "video" and "music" categories for now.
- [x] Extend the category filter functionality on projects.html to allow filtering by multiple categories simultaneously (e.g. show both "video" and "music" projects together). Update the UI to reflect multi-category selection. Extend the category data structure in app/**init**.py to support multiple categories per project if needed.

## Dynamic Content

- [x] Consolidate app/run.py and app/**init**.py to streamline application initialization and configuration. Move all dynamic content definitions (projects, categories, etc.) into a single configuration file or section for easier maintenance. Refactor templates to pull all dynamic content from this centralized source.
- [x] Move all content data from data.py into a single structured JSON file (e.g. content.json) that can be easily edited and updated without modifying code. Update app/**init**.py to load this JSON file at startup and populate the necessary variables for use in templates. Document the structure of the JSON file in the README.md for easy content management by non-developers.
- [x] Move all page metadata (title, description, keywords, open graph tags) into a separate metadata.json file. Update templates to pull metadata from this structured source for better SEO management. Document the metadata structure and how to update it in the README.md.
- [x] Remove any deprecated files or stale content from the project to keep the codebase clean and maintainable. Ensure that all references to removed files are also cleaned up in the code and documentation.
- [x] Move content from `bio.html` into `content.json` and update the template to render this content dynamically. This will allow for easier updates to the biography section without modifying the HTML template directly.
- [x] Move Social Contacts from `contact.html` into `content.json`, extend existing entries if possible, and update the template to render social media links dynamically. This will allow for easy updates to social media profiles without changing the HTML code.

## Revision 2026-04-25

- [x] Move `featured-projects-section` section in `projects.html` before the full project list `projects-list`.
- [x] Format the `projects-list` section to display projects in a grid layout with consistent spacing and alignment.
- [x] Add CSS classes for `project-featured-image` to make the images fit within their containers with consistent dimensions and aspect ratios.
- [x] Create grid layout for `featured-projects-list` section on `projects.html`, display featured projects in a visually appealing way, with images fitting within their containers.
