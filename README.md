# kittosays site

Live: https://kittosays.kittoweb.workers.dev (Cloudflare Workers, redeploys on every push to `main`).

Edit the sources in `_src/`, then run `python3 _src/build.py` and commit everything:
- `_src/offers.json`: needs and offers (what you get, the catch, verdict, code, link, posts that featured it).
- `_src/posts/*.md`: blog articles (front matter at the top; `{{offer:id}}` drops an offer card).
- The build writes `index.html`, `blog/`, `_redirects` (short links like /roar), `sitemap.xml` and `robots.txt`.
`.assetsignore` keeps `_src/` and this README off the live site.
