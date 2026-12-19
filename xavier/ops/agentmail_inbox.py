"""Create Xavier's own AgentMail inbox if it doesn't exist. Prints only the address."""
import json
import os
import sys
import urllib.request

KEY = os.environ["AGENTMAIL_API_KEY"]
USERNAME = sys.argv[1] if len(sys.argv) > 1 else "prof-xavier"
API = "https://api.agentmail.to/v0"


def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        print(f"{method} {path} -> HTTP {e.code}: {e.read()[:300].decode(errors='replace')}")
        sys.exit(1)


inboxes = call("GET", "/inboxes?limit=100").get("inboxes", [])
want = f"{USERNAME}@agentmail.to"
existing = [i for i in inboxes if i.get("inbox_id") == want or i.get("email") == want]
if existing:
    print("exists:", want)
else:
    d = call("POST", "/inboxes", {"username": USERNAME, "display_name": "Professor Xavier"})
    print("created:", d.get("inbox_id") or d.get("email"))
