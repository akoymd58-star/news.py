import os, sys, json, html, time, urllib.request, urllib.parse
import xml.etree.ElementTree as ET

BLOG_ID = "964871385563668174"
MODEL = "gemini-3.5-flash-lite"

FEEDS = {
    "Bangladesh": ["https://www.dhakatribune.com/feed/",
                   "https://feeds.bbci.co.uk/bengali/rss.xml"],
    "China": ["https://feeds.bbci.co.uk/news/world/asia/china/rss.xml"],
    "India": ["https://feeds.bbci.co.uk/news/world/asia/india/rss.xml"],
    "USA": ["https://feeds.bbci.co.uk/news/world/us_and_canada/rss.xml"],
}

def request(url, data, headers):
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Error {e.code} from {url}: {e.read().decode()}")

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

def gemini(prompt):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    data = request(url, json.dumps(body).encode(),
                   {"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_KEY"]})
    return "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"])

def access_token():
    form = {k.lower(): os.environ[k] for k in ("CLIENT_ID", "CLIENT_SECRET", "REFRESH_TOKEN")}
    form["grant_type"] = "refresh_token"
    return request("https://oauth2.googleapis.com/token",
                   urllib.parse.urlencode(form).encode(), {})["access_token"]

def post(title, prompt, keyword, sources=(), draft=False):
    text = gemini(prompt)
    content = f'<p><img src="https://loremflickr.com/800/400/{keyword},news" style="width:100%"></p>'
    content += "".join(f"<p>{html.escape(l)}</p>" for l in text.splitlines() if l.strip())
    if sources:
        content += "<p>সূত্র / Sources:</p><ul>" + "".join(
            f'<li><a href="{html.escape(u)}">{html.escape(t)}</a></li>' for t, u in sources) + "</ul>"
    url = f"https://www.googleapis.com/blogger/v3/blogs/{BLOG_ID}/posts/"
    if draft:
        url += "?isDraft=true"
    request(url, json.dumps({"title": title, "content": content}).encode(),
            {"Content-Type": "application/json", "Authorization": "Bearer " + access_token()})
    print("Posted:", title)
    time.sleep(15)

def news(title, country, language, draft=False):
    items = headlines(country)
    prompt = (f"Using ONLY these headlines, write a short news roundup about {country} in simple {language}. "
              "Skip headlines not about that country. Do not add any facts, numbers or names "
              "that are not in the headlines. No markdown.\n\n"
              + "\n".join(t for t, u in items))
    post(title, prompt, country, items, draft)

mode = sys.argv[1]
print("Starting:", mode)
countries = [("বাংলাদেশ", "Bangladesh"), ("চীন", "China"), ("ভারত", "India"), ("যুক্তরাষ্ট্র", "USA")]

if mode == "test":
    news("টেস্ট পোস্ট", "Bangladesh", "Bengali", draft=True)
elif mode == "morning":
    for bn, en in countries:
        news(f"{bn} - আজকের খবর", en, "Bengali")
    for bn, en in countries:
        news(f"{en} - Today Top News", en, "English")
else:
    post("আজকের কাজের আর্টিকেল",
         "মানুষের কাজে লাগবে এমন একটি আর্টিকেল বাংলায় ৫০০ শব্দে লিখো। শুধু আর্টিকেলটা লিখো, markdown ছাড়া।", "lifestyle")
