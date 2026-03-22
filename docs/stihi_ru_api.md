# Stihi.ru API Notes

Reverse-engineered on 2026-03-17 19:12:28 +04.

## Summary

`stihi.ru` does not expose an obvious public JSON or REST API for anonymous content access.

What is publicly available is a stable set of server-rendered HTML endpoints, mostly legacy routes with:

- `Content-Type: text/html; charset=windows-1251`
- predictable URL patterns
- list/detail pages suitable for scraping
- some legacy `cgi-bin/*.pl` endpoints returning HTML, not JSON

Practical conclusion for development:

- treat the site as an HTML source, not as a JSON API
- always decode responses from `windows-1251` to UTF-8
- parse HTML structure, links, and text blocks
- do not assume modern pagination or normalized query syntax

## What Was Checked

- homepage network activity in a real browser
- raw HTML of public pages with `curl`
- legacy scripts referenced by the site
- likely public endpoints such as `/api`, `/rss`, `/sitemap.xml`

Observed result:

- no public JSON/XHR API was detected on the homepage or search flow
- `/api/` returns `404 Not Found`
- `/rss` returns `404 Not Found`
- `/sitemap.xml` returns `404 Not Found`
- the site is primarily classic server-rendered HTML

## Transport And Encoding

- Base URL: `https://stihi.ru`
- Typical response header: `Content-Type: text/html; charset=windows-1251`
- Example:

```bash
curl -I -L https://stihi.ru/search.html
```

For scraping:

```bash
curl -s 'https://stihi.ru/avtor/agnija2' | iconv -f windows-1251 -t utf-8
```

## Public Read Endpoints

### 1. Author page

- Pattern: `/avtor/{author_slug}`
- Example: `https://stihi.ru/avtor/agnija2`

Returns HTML with:

- author name
- profile text / bio
- publication date on portal
- counters: works, received reviews, written reviews, readers
- list of works
- optional external links section

Useful fields to parse:

- `<h1>`: author name
- counters block near `Произведений`, `Получено рецензий`, `Написано рецензий`, `Читателей`
- work links inside `<li><a href="/YYYY/MM/DD/ID" class="poemlink">...`

### 2. Author pagination

- Pattern: `/avtor/{author_slug}&s={offset}`
- Example: `https://stihi.ru/avtor/agnija2&s=50`

Important:

- this is a legacy URL shape
- pagination is not `?start=50`
- the page itself links to `&s=50`, `&s=100`, etc.

### 3. Poem / work page

- Pattern: `/{YYYY}/{MM}/{DD}/{id}`
- Example: `https://stihi.ru/2026/03/17/12`

Returns HTML with:

- poem title
- author link
- full text
- copyright block
- publication certificate number
- last review preview
- links to readers and review pages

Useful fields to parse:

- `<h1>`: title
- `.titleauthor a[href^="/avtor/"]`: author
- `.text`: poem body
- `Свидетельство о публикации №...`

### 4. Author search

- Main UI page: `/search.html`
- Search endpoint: `/cgi-bin/search.pl`

Observed forms:

- `/search.html` contains `POST /cgi-bin/search.pl`
- homepage search uses `GET /cgi-bin/search.pl`

Both GET and POST were observed to return equivalent HTML search results.

Parameters:

- `string`: author name query

Examples:

```bash
curl -s 'https://stihi.ru/cgi-bin/search.pl?string=%C0%E3%ED%E8%FF+%C0%ED%E4%F0%E5%E5%E2%E0' | iconv -f windows-1251 -t utf-8
curl -s -X POST -d 'string=%C0%E3%ED%E8%FF+%C0%ED%E4%F0%E5%E5%E2%E0' https://stihi.ru/cgi-bin/search.pl | iconv -f windows-1251 -t utf-8
```

Response format:

- HTML page with a `Найдены авторы:` list
- each result links to `/avtor/{slug}`

### 5. Comments / reviews for a poem

- Full comments page: `/comments.html?{poem_path}`
- Example: `https://stihi.ru/comments.html?2026/03/17/12`

Returns HTML with expanded reviews and nested notes.

Related compact list view:

- `/board/list.html?rec_text={poem_path}&list=short`
- Example: `https://stihi.ru/board/list.html?rec_text=2026/03/17/12&list=short`

Useful fields:

- reviewer link
- review datetime
- review text
- nested notes / replies
- links to individual review pages

### 6. Single review page

- Pattern: `/rec.html?{YYYY}/{MM}/{DD}/{review_id}`
- Example: `https://stihi.ru/rec.html?2026/03/17/22245`

Returns HTML with:

- one review body
- author and work references
- links back to poem, author review lists, reviewer review lists
- link to board archive by date

### 7. Reader list for a poem

- Pattern: `/readers.html?{poem_path}`
- Example: `https://stihi.ru/readers.html?2026/03/17/12`

Returns HTML table with:

- reader name or anonymous marker
- date
- time
- source page

Pagination:

- `&start={offset}`
- example: `/readers.html?2026/03/17/12&start=20`

### 8. Reader list for an author

- Pattern: `/readers.html?{author_slug}`
- Example: `https://stihi.ru/readers.html?agnija2`

Returns HTML table with:

- reader
- poem read
- date/time
- source

### 9. Reviews archive / board by date

- Pattern: `/board/list.html?...`
- Also linked via `/cgi-bin/board.pl?...`

Observed example:

- `https://stihi.ru/cgi-bin/board.pl?topic=&year=2026&month=03&day=17&list=short`

Returns HTML with:

- review archive for a specific date
- calendar navigation
- links to individual review pages

Important:

- despite `cgi-bin`, the response is still HTML
- this is a useful discovery endpoint for crawling fresh review activity

### 10. Rating

- Main page: `/rating.html`
- Pagination pattern: `/rating.html?2`, `/rating.html?3`, ...

This is another legacy URL pattern.

Returns HTML table with:

- rank
- poem link
- author link
- rating value

### 11. Poems discovery pages

- `/poems/`
- `/poems/list.html`
- `/poems/list.html?topic={code}`

`/poems/list.html` acts as a rubricator and exposes topic codes, for example:

- `topic=01` love lyrics
- `topic=02` landscape lyrics
- `topic=03` no category
- `topic=10` poems for children
- `topic=17` philosophical lyrics

This is useful for thematic crawling.

### 12. Authors discovery pages

- `/authors/`
- `/authors/editor.html`
- `/authors/invitations.html`
- `/authors/online.html`

These return HTML and can be used to discover author pages.

### 13. Encyclopedia

- `/cgi-bin/encyclopedia.pl`

Observed parameters:

- `word`
- `letter`

This is not part of the core literature content graph, but it is another legacy HTML endpoint.

## Non-API / Not Found

The following did not reveal a public machine API:

- `/api/` -> `404`
- `/rss` -> `404`
- `/sitemap.xml` -> `404`

No public JSON endpoints were observed during browser inspection of the homepage or author search flow.

## Likely Internal Or Write-Oriented Endpoints

These were observed in HTML or JS, but were not documented here as usable public data APIs:

- `/addrec.html?...`
- `/addnotes.html?...`
- `/complain.html?...`
- `/login/messages.html?...`
- `/login/promo.html?...`
- `/cgi-bin/complain.pl`
- `/cgi-bin/form.pl`

They appear related to authenticated actions, moderation, or content submission.

## robots.txt

Observed contents:

```text
User-Agent: *
Host: stihi.ru
Disallow: /go
Disallow: /board
Disallow: /login
Disallow: /complain.html
Disallow: /addrec.html
Disallow: /addnotes.html
Disallow: /author.html
```

Implications:

- search engine indexing is discouraged for some sections
- this is not the same as an access restriction, but agents should still respect polite crawling

## Recommended Scraping Strategy

### Minimal content graph

1. Discover authors via `/authors/`, `/search.html`, or known author slugs.
2. Fetch `/avtor/{slug}`.
3. Extract poem links `/{YYYY}/{MM}/{DD}/{id}`.
4. Fetch poem pages.
5. Optionally expand:
   - `/comments.html?{poem_path}`
   - `/readers.html?{poem_path}`
   - `/rec.html?...`
   - `/rating.html`
   - `/board/list.html?...`

### Parsing rules

- always decode `windows-1251`
- parse HTML, not network XHR
- expect old-school markup and inconsistent CSS classes between old/new templates
- preserve relative links exactly as emitted by the site
- do not normalize away legacy query shapes like `rating.html?2` or `/avtor/slug&s=50`

### Practical caution

- do not assume stable DOM class names across all templates
- title/body/links are more reliable than CSS classes
- anonymous readers appear as plain text, not links
- some pages include both old and new layout variants

## Ready-To-Use Curl Examples

```bash
# Author page
curl -s 'https://stihi.ru/avtor/agnija2' | iconv -f windows-1251 -t utf-8

# Author search
curl -s 'https://stihi.ru/cgi-bin/search.pl?string=%C0%E3%ED%E8%FF+%C0%ED%E4%F0%E5%E5%E2%E0' | iconv -f windows-1251 -t utf-8

# Poem page
curl -s 'https://stihi.ru/2026/03/17/12' | iconv -f windows-1251 -t utf-8

# Reviews for a poem
curl -s 'https://stihi.ru/comments.html?2026/03/17/12' | iconv -f windows-1251 -t utf-8

# Readers for a poem
curl -s 'https://stihi.ru/readers.html?2026/03/17/12' | iconv -f windows-1251 -t utf-8

# Daily review archive
curl -s 'https://stihi.ru/cgi-bin/board.pl?topic=&year=2026&month=03&day=17&list=short' | iconv -f windows-1251 -t utf-8
```

## Final Conclusion

For anonymous access, `stihi.ru` should currently be modeled as:

- no public JSON API found
- a stable HTML interface with deterministic routes
- a legacy `cgi-bin` HTML endpoint set that works as a de facto read API

For AI-agent development, the correct integration approach is:

- scraper/parser over public HTML
- robust charset handling
- route-specific extractors for author, poem, comments, readers, rating, and board pages
