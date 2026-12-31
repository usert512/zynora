"""ZYNORA Python client.

ব্যবহার:
    import zynora
    zynora.base_url = "https://তোমার-tunnel-address"
    zynora.api_key = "তোমার-api-key"
    print(zynora.chat("হ্যালো"))
"""
import json
import sys
import urllib.request
import urllib.error

base_url = ""
api_key = ""


def _cfg(name):
    # zynora.api_key = "..." লিখলে মানটা package-এ থাকে, এখান থেকে পড়ি
    pkg = sys.modules.get("zynora")
    val = getattr(pkg, name, "") if pkg else ""
    return val or globals().get(name, "")


class ZynoraError(Exception):
    pass


def _check():
    if not _cfg("base_url"):
        raise ZynoraError("আগে zynora.base_url সেট করো (server-এর tunnel address)")
    if not _cfg("api_key"):
        raise ZynoraError("আগে zynora.api_key সেট করো")


def _post(path, payload):
    _check()
    url = _cfg("base_url").rstrip("/") + path
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("Authorization", "Bearer " + _cfg("api_key"))
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        raise ZynoraError("Server error %s: %s" % (e.code, body[:300]))
    except urllib.error.URLError as e:
        raise ZynoraError("Server-এ পৌঁছানো যাচ্ছে না: %s" % e.reason)


def _get(path):
    _check()
    url = _cfg("base_url").rstrip("/") + path
    req = urllib.request.Request(url, method="GET")
    req.add_header("Authorization", "Bearer " + _cfg("api_key"))
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        raise ZynoraError("Server error %s: %s" % (e.code, body[:300]))
    except urllib.error.URLError as e:
        raise ZynoraError("Server-এ পৌঁছানো যাচ্ছে না: %s" % e.reason)


def chat(message):
    """ZYNORA-কে প্রশ্ন করো, উত্তর text হিসেবে ফেরত আসবে।"""
    result = _post("/v1/chat/completions", {
        "model": "zynora",
        "messages": [{"role": "user", "content": message}],
    })
    return result["choices"][0]["message"]["content"]


def learn(topic):
    """বাইরের AI-এর কাছ থেকে শিখে memory-তে রাখতে বলো।"""
    return _post("/api/v1/learn", {"topic": topic})


def teach(question, answer):
    """প্রশ্ন-উত্তর শিখিয়ে দাও।"""
    return _post("/api/v1/teach", {"question": question, "answer": answer})


def remember(text):
    """একটা তথ্য memory-তে রাখো।"""
    return _post("/api/v1/memory", {"text": text})


def models():
    """Server-এ কোন model আছে দেখো।"""
    return _get("/v1/models")
