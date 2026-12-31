import os, json, urllib.request
import zynora
zynora.base_url = os.environ["ZYNORA_BASE_URL"]
zynora.api_key = os.environ["ZYNORA_API_KEY"]
TOKEN = os.environ["BOT_TOKEN"]
API = f"https://api.telegram.org/bot{TOKEN}"
def call(method, **kw):
    req = urllib.request.Request(API+"/"+method, data=json.dumps(kw).encode(), headers={"Content-Type":"application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())
offset = 0
while True:
    try:
        for u in call("getUpdates", offset=offset, timeout=30).get("result", []):
            offset = u["update_id"]+1
            m = u.get("message") or {}
            text = m.get("text","").strip()
            chat_id = (m.get("chat") or {}).get("id")
            if not text or not chat_id: continue
            if text == "/start":
                reply = "আমি ZYNORA। আমাকে প্রশ্ন করো।"
            else:
                try: reply = zynora.chat(text)
                except Exception as e: reply = "দুঃখিত, এখন উত্তর দিতে পারছি না।"
            call("sendMessage", chat_id=chat_id, text=reply[:4000])
    except Exception:
        import time; time.sleep(5)
