"""Build postman/NamingFox_API.postman_collection.json from scripts/wait-for-search.js.

Run after editing the script: python3 scripts/build_collection.py
The collection holds no key: the importer sets the collection variable `namingfox_key`.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
WAIT = (ROOT / "scripts" / "wait-for-search.js").read_text().splitlines()
API = "https://api.namingfox.com/v1"


def req(name, method, path, desc, body=None, wait=False, auth=True, headers=()):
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
    if wait:
        item["event"] = [{"listen": "test", "script": {"type": "text/javascript", "exec": WAIT}}]
    return item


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
    "variable": [{"key": "namingfox_key", "value": ""}, {"key": "search_id", "value": ""}],
    "item": [
        {"name": "1 Check", "item": [
            req("Packs and prices (no key)", "GET", "/packs", "Credit packs and prices. Needs no key.", auth=False),
            req("Account (key check)", "GET", "/account",
                "Free. 200 with your balance for a valid key, 401 bad_key for a wrong one."),
        ]},
        {"name": "2 Search", "item": [
            req("Start a search and wait for the names", "POST", "/searches",
                "Answers 202 with an id at once. The post-response script waits until the search is done "
                "(1 to 9 minutes) and shows the names in Test Results and Body > Visualization. "
                "Holds 1 credit per name asked for (rules.target) and keeps 1 per name delivered.",
                body=SEARCH, wait=True,
                headers=[("Content-Type", "application/json"), ("Idempotency-Key", "{{$guid}}")]),
            req("Get a search (waits if still running)", "GET", "/searches/{{search_id}}",
                "Free. Reads one search. If it is still running, the script waits until it is done.", wait=True),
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
assert json.loads(out.read_text())["item"][1]["item"][0]["event"][0]["script"]["exec"] == WAIT
print("wrote", out.relative_to(ROOT))
