"""Build postman/NamingFox_API.postman_collection.json: run python3 scripts/build_collection.py

The collection has no scripts. The search is 3 plain requests: start, check status, get the result.
The collection holds no key: the importer sets the collection variable `namingfox_key`.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
API = "https://api.namingfox.com/v1"


def req(name, method, path, desc, body=None, auth=True, headers=()):
    url = API + path
    raw_path, _, query = path.partition("?")
    item = {
        "name": name,
        "request": {
            "method": method,
            "header": [{"key": k, "value": v} for k, v in headers],
            "url": {"raw": url, "protocol": "https", "host": ["api", "namingfox", "com"],
                    "path": ["v1"] + [p for p in raw_path.split("/") if p],
                    **({"query": [{"key": k, "value": v} for k, v in (q.split("=") for q in query.split("&"))]}
                       if query else {})},
            "description": desc,
        },
    }
    if body is not None:
        item["request"]["body"] = {"mode": "raw", "raw": json.dumps(body, indent=2),
                                   "options": {"raw": {"language": "json"}}}
    if not auth:
        item["request"]["auth"] = {"type": "noauth"}
    return item


PASTE = "PASTE_ID_HERE"
SEARCH = {"description": "A booking app for dog walkers in small towns.",
          "rules": {"tlds": ["com"], "max_words": 2, "words": "easy", "min_score": 7.0, "target": 3}}

collection = {
    "info": {
        "name": "NamingFox API",
        "description": "Domain names for a product description: written for it, checked against the registry, "
                       "scored 1 to 10 with reasons. Set the collection variable `namingfox_key` to your key "
                       "(`nf_live_...`, from https://namingfox.com/account). Docs: https://github.com/GoatD3V/namingfox-api",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
    },
    "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{namingfox_key}}", "type": "string"}]},
    "variable": [{"key": "namingfox_key", "value": ""}],
    "item": [  # the steps in order, then the extras (owner 2026-12-09: a clear 1, 2, 3, 4, 5)
        req("1 Credits and money left", "GET", "/account",
            "Free. credits_left (1 credit = 1 name at the standard level), money_left_usd (what those credits are worth) and "
            "paid_usd_total. A wrong key answers 401 bad_key."),
        req("2 New search", "POST", "/searches",
            "Write your product in description. Answers 202 at once with the search id: copy it. The search runs "
            "1 to 9 minutes. Holds 1 credit for each name asked for (rules.target) at min_score 7.0, and 2, 3, 5 or 10 at "
            "7.5, 8.0, 8.5 or 9.0. A name under that level costs the price of its own level; the rest comes back.",
            body=SEARCH, headers=[("Content-Type", "application/json")]),
        req("3 Check status", "GET", "/searches/" + PASTE,
            f"Free. Put the id from step 2 in the URL in place of {PASTE}, then send. "
            "status running = not finished: send again in a minute. done = go to step 4."),
        req("4 Get result", "GET", "/searches/" + PASTE,
            f"Free. Same call as step 3: put the id in the URL in place of {PASTE}. domains on top lists the names, "
            "highest estimated value first. The full report (score, reasons, runners-up) is below it."),
        req("5 Buy credits", "POST", "/invoices",
            "pack: starter (10 names, $19), standard (50, $45) or pro (150, $99). Answers invoice_url, a crypto "
            "payment page: open it and pay. Credits arrive when the payment confirms; step 1 then shows them. "
            "Nothing is charged until someone pays on that page.",
            body={"pack": "starter"}, headers=[("Content-Type", "application/json")]),
        {"name": "More", "item": [
            req("Packs and prices (no key)", "GET", "/packs", "Credit packs and prices. Needs no key.", auth=False),
            req("List my searches", "GET", "/searches?limit=5", "Free. Newest first; page with next_cursor."),
            req("Payment status", "GET", "/invoices/PASTE_INVOICE_ID",
                "Free. Put the id from step 5 in the URL in place of PASTE_INVOICE_ID. status: waiting, confirming, "
                "paid, expired, underpaid or failed."),
        ]},
    ],
}

out = ROOT / "postman" / "NamingFox_API.postman_collection.json"
out.write_text(json.dumps(collection, indent=2) + "\n")
assert "event" not in out.read_text() and out.read_text().count(PASTE) == 6  # no scripts; id slot in steps 3 and 4
print("wrote", out.relative_to(ROOT))
