FEEDS = {
    "Bangladesh": ["https://www.dhakatribune.com/feed/",
                   "https://feeds.bbci.co.uk/bengali/rss.xml"],
    "China": ["https://feeds.bbci.co.uk/news/world/asia/china/rss.xml"],
    "India": ["https://feeds.bbci.co.uk/news/world/asia/india/rss.xml"],
    "USA": ["https://feeds.bbci.co.uk/news/world/us_and_canada/rss.xml"],
}

def headlines(country):
    for url in FEEDS[country]:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                items = ET.fromstring(r.read()).findall(".//item")[:6]
            if items:
                return [(i.findtext("title"), i.findtext("link")) for i in items]
        except Exception as e:
            print("Feed failed:", url, e)
    sys.exit("No news found: " + country)
