# Chun-Wei Li — Personal Website

Open `index.html` for Traditional Chinese or `index.en.html` for English. The site uses static HTML, CSS, and JavaScript and runs without a build step or a web server.

## Project layout

- `index.html` and `index.en.html` are the site entry points. Their styles, scripts, and portrait live in `pages/home/`.
- `pages/` contains separate folders for skills, research, projects, and the journal. A page’s own styles, scripts, and images live in its folder, with images under `assets/`.
- `shared/` contains the site layout, reusable card and detail styles, and the favicon. The homepage also uses the WTM logo and its styles from `pages/wtm/`.
- Keep the images used by the site with their pages so they can be published with the HTML. The unused TCSE conference photo is excluded from Git.

## Add a journal post

1. Copy `pages/journal/posts/go-composition/` into a new folder under `pages/journal/posts/`. Use a short slug such as `design-notes`.
2. Write the post in `index.html` and, if available, `index.en.html`. Put its images in that post’s `assets/` and update the language links. List books or papers cited by the post in its References footer.
3. Add one entry to `pages/journal/posts.js` with the folder’s slug, a date in `YYYY-MM-DD` format, and a title, category, and description per available language (`zh-Hant` or `en`). Both journal listings update from this file and sort newest first.
