import json, os, urllib.request

WEBHOOK = os.environ["WEBHOOK_URL"]
API = "https://www.toontownrewritten.com/api/invasions"
UA = "invasion-notifier (personal use)"
WANTED = json.load(open("config.json"))["wanted"]
STATE = "state.json"

def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req) as r:
        return json.load(r)

def notify(text):
    body = json.dumps({"content": text}).encode()
    req = urllib.request.Request(
        WEBHOOK, data=body,
        headers={"Content-Type": "application/json", "User-Agent": UA})
    urllib.request.urlopen(req)

try:
    data = get_json(API)
except Exception as e:
    print("API error:", e)
    raise SystemExit(0)
if data.get("error") is not None:
    raise SystemExit(0)

now = {f"{d}|{v['type']}": v for d, v in data["invasions"].items()}
try:
    seen = set(json.load(open(STATE)))
except FileNotFoundError:
    seen = None

if seen is not None:
    for key, v in now.items():
        if key not in seen:
            if WANTED and not any(w.lower() in v["type"].lower() for w in WANTED):
                continue
            district = key.split("|")[0]
            notify(f"コグ侵略が始まりました\n{v['type']} / {district}\n進行: {v['progress']}")

json.dump(sorted(now), open(STATE, "w"), ensure_ascii=False)
