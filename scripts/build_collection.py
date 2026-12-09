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
          "rules": {"tlds": ["com"], "max_words": 2, "words": "easy", "min_score": 8.5, "target": 3}}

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
    "item": [
        {"name": "1 Check", "item": [
            req("Packs and prices (no key)", "GET", "/packs", "Credit packs and prices. Needs no key.", auth=False),
            req("Account (key check)", "GET", "/account",
                "Free. 200 with your balance for a valid key, 401 bad_key for a wrong one."),
        ]},
        {"name": "2 Search", "item": [
            req("1 Start a search", "POST", "/searches",
                "Answers 202 at once with the search id. Copy the id. The search runs 1 to 9 minutes. "
                "Holds 1 credit per name asked for (rules.target) and keeps 1 per name delivered.",
                body=SEARCH, headers=[("Content-Type", "application/json")]),
            req("2 Check status", "GET", "/searches/" + PASTE,
                f"Free. Put the id from 1 in the URL in place of {PASTE}, then send. "
                "status running = not finished: send again in a minute. done = go to 3."),
            req("3 Get the result", "GET", "/searches/" + PASTE,
                f"Free. Same call as 2: put the id in the URL in place of {PASTE} and send when 2 says done. "
                "The names are in names, each with score, reasoning and registry."),
            req("List my searches", "GET", "/searches?limit=5", "Free. Newest first; page with next_cursor."),
        ]},
        {"name": "3 Credits", "item": [
            req("Buy a credit pack (crypto invoice)", "POST", "/invoices",
                "Answers invoice_url, a hosted crypto payment page. Credits arrive when the payment confirms. "
                "Nothing is charged until someone pays on that page.",
                body={"pack": "starter"}, headers=[("Content-Type", "application/json")]),
        ]},
    ],
}

out = ROOT / "postman" / "NamingFox_API.postman_collection.json"
out.write_text(json.dumps(collection, indent=2) + "\n")
assert "event" not in out.read_text() and out.read_text().count(PASTE) == 6  # no scripts; id slot in 2 and 3
print("wrote", out.relative_to(ROOT))
