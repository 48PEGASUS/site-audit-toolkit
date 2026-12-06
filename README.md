# Site audit toolkit

**Label:** Working script

## What it is

Python and shell scripts for checking a website before and after a launch:

- `crawl.py`: crawls pages from a URL list and records titles, meta descriptions, headings, canonical tags and status codes
- `outbound_links.py`: lists and checks outbound links
- `static_links.py`: checks every internal link in a local static site folder and writes `links.json`
- `gzserver.py`: a tiny local server that serves gzip, so you can preview a static build the way a CDN serves it
- `lighthouse.sh`: runs Lighthouse (performance, accessibility, SEO, best practices) on a list of paths

## How to run

```bash
pip install -r requirements.txt

# Crawl the URLs in a text file (one per line)
cp urls.example.txt urls.txt
python crawl.py urls.txt crawl.json

# Check links in a local static build
python static_links.py https://example.com ./site

# Lighthouse (needs Node and `npm i -g lighthouse`)
cp paths.example.txt paths.txt
./lighthouse.sh https://example.com paths.txt
```

Only audit sites you own or have permission to test.

## Screenshots

Screenshots coming soon.

---

Built by 48PEGASUS · [jgbrowning.com](https://jgbrowning.com)
