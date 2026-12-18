# Owen Fugger – Portfolio Website

My personal portfolio site, live at **[owenfugger.ca](https://owenfugger.ca)**.

It covers who I am, the projects I've worked on, and my resume. I'm a third-year computer science student at Dalhousie University, focusing on cybersecurity, and I'm looking for a co-op or internship.

## Built with

- HTML, CSS and a little JavaScript, designed mobile first
- A small Python site generator (`build.py`) using Jinja2 templates and JSON data
- Hosted on GitHub Pages with a custom domain

## Building

```
pip install -r requirements.txt
python build.py
python -m http.server 8000 --directory _site
```

The built site goes to `_site/` (not committed). `python check_links.py` checks it for broken links.

On every push, GitHub Actions ([deploy.yml](.github/workflows/deploy.yml)) builds and checks the site, and pushes to `main` publish it to GitHub Pages.

## Accessibility

Accessibility is a main focus of this site. It aims for WCAG AA:

- Colour contrast meets AA ratios
- Semantic HTML with labelled navigation and sections
- Alt text on all images
- Demos use video with controls instead of autoplaying GIFs
- Responsive layout for mobile and desktop

## Structure

```
build.py                Renders the templates into _site/ and writes sitemap.xml
src/data/projects.json  Every project's title, summary, links, stats and card image
src/templates/          Page templates (base.html is the shared layout)
src/templates/projects/ One write-up per project, extending writeup.html
static/                 Copied as-is: styles.css, main.js, images, icons, resume.pdf, CNAME
```

## Contact

- GitHub: [JUMBOwen06](https://github.com/JUMBOwen06)
- LinkedIn: [Owen Fugger](https://www.linkedin.com/in/owen-fugger-933001389/)