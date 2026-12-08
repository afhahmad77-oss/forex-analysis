import json, sqlite3, time, urllib.request, ssl
from datetime import datetime, timedelta, timezone

KABUL = timezone(timedelta(hours=4, minutes=30))
CACHE_DB = "cache.db"
FF_URL = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"
MYMEMORY_URL = "https://api.mymemory.translated.net/get"

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE


def _get(url, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            return urllib.request.urlopen(req, timeout=15, context=ctx).read().decode("utf-8", "ignore")
        except Exception as e:
            last = e
            time.sleep(2 * (i + 1))
    raise last


def get_ff_events():
    """Get Forex Factory weekly calendar."""
    data = json.loads(_get(FF_URL))
    now = datetime.now(KABUL)
    rows = []
    for e in data:
        if e.get("country") not in ("EUR", "USD"):
            continue
        dt = datetime.fromisoformat(e["date"]).astimezone(KABUL)
        rows.append({
            "title": e.get("title", ""),
            "country": e.get("country", ""),
            "datetime": dt,
            "impact": e.get("impact", ""),
            "forecast": e.get("forecast", ""),
            "previous": e.get("previous", ""),
            "state": "RELEASED" if dt < now else "UPCOMING",
        })
    rows.sort(key=lambda r: r["datetime"])
    return rows


def translate_text(text, langpair="en|ps"):
    """Translate via MyMemory API with cache."""
    conn = sqlite3.connect(CACHE_DB)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS translations (key TEXT PRIMARY KEY, value TEXT)")
    key = f"{langpair}:{text}"
    c.execute("SELECT value FROM translations WHERE key=?", (key,))
    row = c.fetchone()
    if row:
        conn.close()
        return row[0]
    try:
        url = f"{MYMEMORY_URL}?q={urllib.request.quote(text)}&langpair={langpair}"
        d = json.loads(_get(url))
        result = d.get("responseData", {}).get("translatedText", text)
        c.execute("INSERT OR REPLACE INTO translations VALUES (?,?)", (key, result))
        conn.commit()
        return result
    except Exception:
        return text
    finally:
        conn.close()


def analyze_risk_clusters(events, window_minutes=60):
    """Group high-impact events into risk windows."""
    hi = [e for e in events if e["impact"] == "High" and e["state"] == "UPCOMING"]
    clusters = {}
    for e in hi:
        k = e["datetime"].strftime("%a %d-%b %H:%M")
        clusters.setdefault(k, []).append(e)
    result = []
    for k, evts in sorted(clusters.items()):
        hrs = (evts[0]["datetime"] - datetime.now(KABUL)).total_seconds() / 3600
        result.append({
            "time": k,
            "count": len(evts),
            "events": [e["title"] for e in evts],
            "hours_away": hrs,
            "level": "tr_luu_khatarnak" if len(evts) >= 4 else "luu_khatarnak",
        })
    return result
