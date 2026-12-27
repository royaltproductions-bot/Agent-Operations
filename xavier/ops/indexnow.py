"""Tell Bing and the other IndexNow search engines about every page in our live sitemap."""
import json, re, urllib.request
from search_pages import KEY, SITE


def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r:
        return r.read().decode()


assert get(f"{SITE}{KEY}.txt").strip() == KEY, "key file is not live"
urls = re.findall(r"<loc>(.+?)</loc>", get(f"{SITE}sitemap.xml"))
for u in urls:
    get(u)  # stops here if a page in the sitemap is missing
print(len(urls), "pages live")
data = json.dumps({"host": SITE.split("/")[2], "key": KEY, "keyLocation": f"{SITE}{KEY}.txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data, {"Content-Type": "application/json; charset=utf-8"})
with urllib.request.urlopen(req, timeout=60) as r:
    print("IndexNow answered", r.status, r.read().decode()[:300])
