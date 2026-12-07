# Chun-Wei Li — Personal Website

Open `index.html` for Traditional Chinese or `index.en.html` for English. The checked-in HTML, CSS, and JavaScript can be opened directly or published to GitHub Pages.

## Project layout

- `index.html` and `index.en.html` are the site entry points. Their styles, scripts, and portrait live in `pages/home/`.
- `pages/` contains separate folders for skills, research, projects, and the journal. A page’s own styles, scripts, and images live in its folder, with images under `assets/`.
- `shared/` contains the site layout, reusable card and detail styles, and the favicon. The homepage also uses the WTM logo and its styles from `pages/wtm/`.
- Keep the images used by the site with their pages so they can be published with the HTML. The unused TCSE conference photo is excluded from Git.
- WTM uses WebP previews for the search example and architecture diagrams. Each preview links to the original PNG, which the image viewer opens on demand.

## Update the shared layout

Edit the common head and sidebar markup in `scripts/templates/`. The labels and contact URLs are in `scripts/build_layout.py`. Each page keeps its own title, content, and page-specific resources. The sections marked with `<!-- layout:... -->` are generated.

From the repo root, run these commands with Python 3.9 or later.

```sh
python scripts/build_layout.py
python scripts/check_site.py
```

Commit both the template changes and the updated HTML. The checker reports the file and line for invalid language pairs, broken local asset or anchor links, duplicate IDs, or mismatched WTM meter values. It also checks that generated blocks match the templates. External links and translation quality still need a separate review.

GitHub Actions runs the same checker after each push. Open the repository's Actions tab and select **Check website** to see the result and any error details. This workflow reports the check result independently of the GitHub Pages deployment.

## Add a journal post

1. Copy `pages/journal/posts/go-composition/` into a new folder under `pages/journal/posts/`. Use a short slug such as `design-notes`.
2. Write the post in `index.html` and `index.en.html`. Put its images in that post’s `assets/` and retain the generated layout markers. List books or papers cited by the post in its References footer.
3. Add one entry to `pages/journal/posts.js` with the folder’s slug, a date in `YYYY-MM-DD` format, and a title, category, and description for each language (`zh-Hant` and `en`). Both journal listings update from this file and sort newest first.
4. Run the layout generator and site checker before committing.
