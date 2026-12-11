import os, sys, json, html, time, urllib.request, urllib.parse

BLOG_ID = "964871385563668174"

def request(url, data, headers):
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Error {e.code}: {e.read().decode()}")

def gemini(prompt):
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent"
    body = {"contents": [{"parts": [{"text": prompt}]}], "tools": [{"google_search": {}}]}
    data = request(url, json.dumps(body).encode(),
                   {"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_KEY"]})
    return "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"])

def access_token():
    form = {k.lower(): os.environ[k] for k in ("CLIENT_ID", "CLIENT_SECRET", "REFRESH_TOKEN")}
    form["grant_type"] = "refresh_token"
    return request("https://oauth2.googleapis.com/token",
                   urllib.parse.urlencode(form).encode(), {})["access_token"]

def post(title, prompt, keyword, draft=False):
    text = gemini(prompt)
    image = f'<p><img src="https://loremflickr.com/800/400/{keyword},news" style="width:100%"></p>'
    content = image + "".join(f"<p>{html.escape(l)}</p>" for l in text.splitlines() if l.strip())
    url = f"https://www.googleapis.com/blogger/v3/blogs/{BLOG_ID}/posts/"
    if draft:
        url += "?isDraft=true"
    request(url, json.dumps({"title": title, "content": content}).encode(),
            {"Content-Type": "application/json", "Authorization": "Bearer " + access_token()})
    print("Posted:", title)
    time.sleep(10)

mode = sys.argv[1]
countries = [("বাংলাদেশ", "Bangladesh"), ("চীন", "China"), ("ভারত", "India"), ("যুক্তরাষ্ট্র", "USA")]

if mode == "test":
    post("টেস্ট পোস্ট", "বাংলাদেশের আজকের ১টি সংবাদ বাংলায় ১০০ শব্দে লিখো।", "Bangladesh", draft=True)
elif mode == "morning":
    for bn, en in countries:
        post(f"{bn} - আজকের গুরুত্বপূর্ণ সংবাদ",
             f"{bn} এর আজকের সবচেয়ে গুরুত্বপূর্ণ ১টি সংবাদ বাংলায় ৩০০ শব্দে সহজ করে নিজের ভাষায় লিখো। শুধু খবরটা লিখো।", en)
    for bn, en in countries:
        post(f"{en} - Today Top News",
             f"Write today's most important news of {en} in 300 words in simple English, in your own words. Only the news.", en)
else:
    post("আজকের কাজের আর্টিকেল",
         "মানুষের কাজে লাগবে এমন একটি আর্টিকেল বাংলায় ৫০০ শব্দে লিখো। শুধু আর্টিকেলটা লিখো।", "lifestyle")
