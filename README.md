# DaBird Tarot website

A small static website for DaBird Tarot. It's plain HTML and CSS: no frameworks, no build step and no JavaScript. Vercel can host it for free.

## What's in this folder

| File | What it is |
|---|---|
| `index.html` | Home page (the landing page for the $33.33 Divine Love Reading) |
| `recorded-energy-reading-by-email.html` | Guide article 1 |
| `questions-to-ask-tarot-about-love.html` | Guide article 2 |
| `what-is-a-channeled-message.html` | Guide: what is a channeled message? (24 Dec 2026) |
| `404.html` | "Page not found" page |
| `styles.css` | The design for every page |
| `fonts/` | The two typefaces (IM Fell English and Jost, both free Google Fonts), stored on the site so pages load fast |
| `favicon.svg`, `apple-touch-icon.png` | The little bird-and-moon icon |
| `og-image.svg`, `og-image.png` | The preview picture shown when someone shares the link (1200 x 630) |
| `robots.txt` | Tells search engines and AI search tools they may read the site |
| `sitemap.xml` | List of pages for Google and Bing |
| `llms.txt`, `llms-full.txt` | Plain-text summaries for AI tools such as ChatGPT, Claude and Perplexity |
| `vercel.json` | Vercel settings: clean addresses (no `.html`) and caching |
| `.vercelignore` | Keeps `_screenshots/` and this README off the live site |
| `_screenshots/` | Preview pictures of the site. You can delete this folder. It isn't part of the site. |

## Put the site online with Vercel

You need a free Vercel account: sign up at https://vercel.com (signing in with GitHub is easiest).

### Option A: drag and drop (quickest)

1. Go to https://vercel.com/new.
2. Look for the option to deploy without Git, or install the Vercel CLI (see the tip below).
3. Drag the whole `dabird-site` folder onto the page.
4. Name the project `dabird-tarot`. That gives you `https://birdydamessanger.online`, the address already written into the files. If that name is taken, choose another and follow "Change the site address" below.
5. Click **Deploy**. After about a minute your site is live.

Tip: if you don't see a drag-and-drop option, use the command line once. Install Node.js, then in a terminal run `npx vercel` inside the `dabird-site` folder and answer the questions. Run `npx vercel --prod` to publish.

### Option B: GitHub import (best for later updates)

1. Create a new repository on GitHub, for example `dabird-site`.
2. Upload every file in this folder to it (on the repo page: **Add file > Upload files**, then drag them in, including the `fonts` folder).
3. Go to https://vercel.com/new and click **Import** next to the repository.
4. Framework preset: **Other**. Leave the build command and output directory empty.
5. Click **Deploy**.

From then on, every change you save to GitHub goes live by itself within a minute.

## Change the site address (when you get your own domain)

All files use this address: `https://birdydamessanger.online`

To switch to your own domain (for example `https://dabirdtarot.com`):

1. In Vercel, open the project, go to **Settings > Domains** and add your domain. Follow Vercel's steps to point the domain at it.
2. Replace `https://birdydamessanger.online` with your new address in every file below. In VS Code, use **Edit > Replace in Files** to do it all at once. Don't add a `/` at the end.

| File | How many times it appears | Where |
|---|---|---|
| `index.html` | 18 | Comment at the top, canonical link, Open Graph and Twitter tags, JSON-LD data |
| `recorded-energy-reading-by-email.html` | 11 | Same places as above |
| `questions-to-ask-tarot-about-love.html` | 11 | Same places as above |
| `what-is-a-channeled-message.html` | 5 | Same places as above |
| `404.html` | 3 | Comment at the top, share-image tags |
| `sitemap.xml` | 4 | Comment at the top, one per page |
| `robots.txt` | 2 | Comment at the top, sitemap line |
| `llms.txt` | 4 | Page links |
| `llms-full.txt` | 12 | Page links |

Each HTML file starts with a comment like `<!-- Site address: ... -->` so you can see the address straight away.

3. Save, redeploy (or push to GitHub), then submit the new sitemap (below).

## Tell Google and Bing about the site

### Google Search Console

1. Go to https://search.google.com/search-console and sign in.
2. Click **Add property**. With your own domain, choose **Domain** and follow the DNS steps. With only the `vercel.app` address, choose **URL prefix**, enter `https://birdydamessanger.online/`, then pick the **HTML tag** method. Paste the tag it gives you into the `<head>` of `index.html` (just under `<meta charset="utf-8">`), redeploy, and click **Verify**.
3. In the left menu, open **Sitemaps**. Type `sitemap.xml` and click **Submit**.
4. Optional: open **URL inspection**, paste your home page address and click **Request indexing**.

### Bing Webmaster Tools

1. Go to https://www.bing.com/webmasters and sign in.
2. The fastest route is **Import from Google Search Console**. Or add the site by hand and verify it the way Bing suggests.
3. Open **Sitemaps**, click **Submit sitemap** and enter `https://birdydamessanger.online/sitemap.xml` (or your own domain).

New sites usually take a few days to a few weeks to appear in search.

## Small edits you might make

- **Change wording:** open the `.html` file in any text editor, change the words between the tags and save. If you change an FAQ answer on the home page, change the same answer in the JSON-LD block at the top of `index.html` too, so they match.
- **Change the Gumroad link:** replace `https://dabirdy.gumroad.com/l/zuibrv` in every file (there are 13 links on the pages, plus some in `llms.txt` and `llms-full.txt`).
- **Add a new reading later:** add it to the page, to the JSON-LD `Service` block and to `llms.txt`.
- **Reviews:** only add real ones, with the buyer's permission. Add star-rating data (`AggregateRating`) only once real reviews are shown on the page.
