# NamingFox API

Give the API a description of a website or product. It writes domain name ideas for it, checks each one
against the domain registry, scores the names it can register from 1 to 10 and sends them back with their
reasons. It is the same search as [namingfox.com](https://namingfox.com), for your code and your agents.

| | |
|---|---|
| Base URL | `https://api.namingfox.com/v1` |
| Auth | `Authorization: Bearer nf_live_...` |
| OpenAPI | [`openapi.json`](openapi.json) (live copy: https://api.namingfox.com/v1/openapi.json) |
| Postman | [`postman/NamingFox_API.postman_collection.json`](postman/NamingFox_API.postman_collection.json) |
| Docs page | https://namingfox.com/docs |
| Prices | https://namingfox.com/pricing |
| Contact | admin@namingfox.com |

## 1. Get a key

Sign in at https://namingfox.com, buy credits, then create an API key on https://namingfox.com/account (the key
unlocks once your account has credits). It starts with `nf_live_` and is shown once. Send it on every call as
`Authorization: Bearer nf_live_...`. One credit balance works on the website and through the API.

Check it, and see what you have left, for free:

```bash
curl https://api.namingfox.com/v1/account -H "Authorization: Bearer $NAMINGFOX_KEY"
# 200 {"credits_left": 10, "money_left_usd": 9.0, "paid_usd_total": 45.0, "email": ..., ...}   valid key
# 401 {"error": {"code": "bad_key", ...}}                                                  wrong or revoked key
```

`credits_left`: 1 credit = 1 name at the standard level (see Credits and payment). `money_left_usd`: what those credits are worth, at the average price you paid
per credit (free credits count $0). `paid_usd_total`: all you paid for packs so far.

## 2. Run a search: start, check status, get the result

A search runs **1 to 9 minutes**. You need no script: 3 plain calls.

**1. Start** (answers `202` at once with the search `id`):

```bash
curl -X POST https://api.namingfox.com/v1/searches \
  -H "Authorization: Bearer $NAMINGFOX_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{"description": "A booking app for dog walkers in small towns.", "rules": {"tlds": ["com"], "target": 5}}'
```

```json
{"id": "Fu10TaBhuHqr", "status": "running", "credits_held": 5, "poll_after_s": 10, "url": "/v1/searches/Fu10TaBhuHqr"}
```

**2. Check status** (free): send the `id` in the URL.

```bash
curl https://api.namingfox.com/v1/searches/Fu10TaBhuHqr -H "Authorization: Bearer $NAMINGFOX_KEY"
```

`"status": "running"` means it is not finished: ask again in 10 seconds or later. `progress.good` is the
number of names found so far. Stop asking after 20 minutes.

**3. Get the result** (free): the same call, when `status` is `done` (or `failed`, reason in `error`).
The answer starts with `domains`, the bare list of names. The full report follows below it. `domains` and
`names` are in the same order: highest estimated value first.

```json
{
  "domains": ["pupstroll.com"],
  "id": "Fu10TaBhuHqr",
  "status": "done",
  "names": [
    {
      "domain": "pupstroll.com",
      "score": 9.1,
      "first_score": 8.9,
      "second_opinion": 9.3,
      "best_fit": "Happy dogs",
      "reasoning": "Pup Stroll gives an owner the right picture before anyone explains the app: a dog going out for a walk. It sounds natural to say you booked through Pup Stroll, though walkers hearing the name alone won't know that getting paid promptly is part of the offer.",
      "first_score_text": "Fit 3.4/4 (fits the main job), recall 2.8/3 (distinctive), ... First score 8.9, second opinion 9.3.",
      "breakdown": [{"key": "fit", "label": "Fit", "value": 0.85, "text": "fits the main job"}],
      "second_breakdown": [{"key": "fit", "label": "Product fit", "value": 0.943, "text": "33 of 35"}],
      "letters": 9,
      "registry": "no record",
      "other_endings": {"io": "no record", "ai": "no record"},
      "estimated_value_usd": 114,
      "missed_rule": null
    }
  ],
  "runners_up": [],
  "credits": {"held": 5, "used": 5},
  "error": null
}
```

`registry: "no record"` means no registration record was found. Confirm at a registrar before you buy:
premium or reserved names can still be refused at checkout.

## 3. Buy credits

Crypto only, prepaid. Pick a pack (`starter`, `standard` or `pro`, see [Credits and payment](#credits-and-payment)):

```bash
curl -X POST https://api.namingfox.com/v1/invoices \
  -H "Authorization: Bearer $NAMINGFOX_KEY" \
  -H "Content-Type: application/json" \
  -d '{"pack": "starter"}'
```

```json
{"id": "Kq3...", "pack": "starter", "credits": 10, "price_usd": 19.0, "status": "waiting",
 "invoice_url": "https://nowpayments.io/payment/?iid=...", "receipt_url": "https://namingfox.com/checkout?invoice=Kq3..."}
```

Open `invoice_url` and pay in the coin you pick there. `receipt_url` is your receipt on namingfox.com: it shows the
status and, once paid, a receipt to print or save as PDF. Add your company name, address and VAT number there.
Anyone with that link can see it, so keep it like a password. The credits arrive when the payment confirms. Follow it with
`GET /invoices/{id}`: `status` goes `waiting`, `confirming`, then `paid` (or `expired`, `underpaid`, `failed`).
`GET /account` then shows the new `credits_left`, `money_left_usd` and `paid_usd_total`. Each coin has a
smallest amount it accepts; the payment page shows it.

## 4. Postman in 1 minute

Import [`postman/NamingFox_API.postman_collection.json`](postman/NamingFox_API.postman_collection.json). Open
the collection, tab **Variables**, set `namingfox_key` to your key and save. Then send the steps in order:

1. **1 Credits and money left**: what you have left.
2. **2 New search**: write your product in `description` and send. Copy the `id` from the answer.
3. **3 Check status**: put the id in the URL in place of `PASTE_ID_HERE` and send. `running` means not
   finished: send again in a minute.
4. **4 Get result**: when step 3 says `done`, put the same id in the URL and send. `domains` on top lists the
   names, highest estimated value first; the full report is below it.
5. **5 Buy credits**: set `pack` in the body and send. Open `invoice_url` and pay. When the payment confirms,
   step 1 shows the new credits.

The collection has no scripts. Steps 3 and 4 are the same call: one for checking, one for the result. The
folder **More** holds the price list, your past searches and the payment status.

## Endpoints

| Method and path | What it does | Costs |
|---|---|---|
| `POST /searches` | Start a search; answers `202` with an `id` | holds the level's price for each name asked for |
| `GET /searches/{search_id}` | Status, progress and results of one search (`domains` on top) | free |
| `GET /searches?limit=&cursor=` | Your searches, newest first | free |
| `GET /account` | Credits left, money left in USD, key and limits (also the key check) | free |
| `GET /packs` | Credit packs and prices (no key needed) | free |
| `POST /invoices` | Buy a credit pack: answers a crypto payment page | the pack price, when paid |
| `GET /invoices/{invoice_id}` | Invoice status | free |

### `POST /searches` body

| Field | Type | Default | Notes |
|---|---|---|---|
| `description` | string, 10 to 600 chars | required | What the website or product does, in plain words |
| `rules.tlds` | array of 1 to 4 | `["com"]` | Endings, best first: `com`, `io`, `ai`, `co`, `app`, `dev`, `net`, `org`. A name is kept on the first ending with no registration record |
| `rules.target` | integer 1 to 10 | `10` | Names wanted. You pay only for names delivered |
| `rules.max_words` | integer 1 to 3 | `2` | Most words in a name, counted the way a reader sees them |
| `rules.words` | `very_easy`, `easy`, `common`, `any` | `easy` | How common every word must be |
| `rules.min_score` | `7.0`, `7.5`, `8.0`, `8.5` or `9.0` | `7.0` | The level: the final score the search looks for. Another value goes down to the level under it. A higher level is rarer, so the search looks longer. When it finds fewer names at the level than you asked for, it fills the list with the next best names, never under 7.0 |

Headers: `Content-Type: application/json`. `Idempotency-Key` is optional and recommended: the same key and
body within 24 hours returns the first search and is never charged twice; the same key with another body
answers `409 idempotency_conflict`. Without it, every POST starts a new search.

## Credits and payment

- **1 credit = 1 name delivered at the standard level** (`min_score` 7.0). A rarer level costs more for each name
  delivered: 2 credits at 7.5, 3 at 8.0, 5 at 8.5 and 10 at 9.0. The level is what the search looks for, not a
  promise. When it finds fewer names at the level than you asked for, it fills the list with the next best names,
  never under 7.0, and a name costs the price of the level its own score reaches (`credits` on each name), never
  more than the level of the search. Example: 5 names asked at 8.5, 3 found there and 2 at 8.0 cost
  3 x 5 + 2 x 3 = 21 credits. A search holds the level's price for each name asked for (`rules.target`). The rest
  comes back when it ends. A search that finds no names costs nothing. `credits.per_name` in a search is the most
  a name can cost, and `credits.used` in the final answer is the charge.
- **The score** is the average of `first_score` (a fixed rubric, see `breakdown`) and `second_opinion` (a review
  of the name as a brand, see `second_breakdown`). `reasoning` is that review in 2 or 3 sentences.
- Packs (`GET /packs`): Starter 10 credits $19, Builder 50 credits $45, Studio 150 credits $99.
- **We take crypto only, prepaid.** `POST /invoices` with `{"pack": "starter" | "standard" | "pro"}`
  answers `invoice_url`, a hosted crypto payment page. Credits arrive when the payment confirms;
  `GET /invoices/{invoice_id}` shows the status.
- Resellers and agent platforms charge their own users any way they like (card, balance, anything). They buy
  their NamingFox credits from us in crypto, the same way.

## Limits

| Limit | Value |
|---|---|
| Per IP | 120 requests and 20 POSTs a minute |
| Per key | 30 searches started an hour, 120 GET requests a minute |
| Per account | 3 running searches, 5 searches with no names a day, 10 invoices an hour |

Over a limit: `429` with `Retry-After` (seconds).

## Errors

Every error has one shape: `{"error": {"code": "...", "message": "...", "docs": "..."}}`. Every answer has an
`X-Request-Id` header; send it to us with any question.

| Code | HTTP | Meaning |
|---|---|---|
| `invalid_request` | 400 | A field is missing or out of range; the message names the field |
| `idempotency_key_required` | 400 | The `Idempotency-Key` header is not 1 to 100 letters, digits and `_ . : -` |
| `bad_cursor` | 400 | Send `next_cursor` exactly as it came back |
| `unknown_pack` | 400 | Use a pack id from `GET /packs` |
| `bad_key` | 401 | No key, a wrong key, or a revoked key |
| `no_credits` | 402 | No credits left: buy a pack |
| `not_found` | 404 | No search or invoice with this id on this account |
| `method_not_allowed` | 405 | This path does not take this method |
| `busy` | 409 | This account already runs 3 searches |
| `idempotency_conflict` | 409 | This `Idempotency-Key` was used with another body |
| `body_too_large` | 413 | The body is over 8 KB |
| `json_only` | 415 | Send JSON with `Content-Type: application/json` |
| `rate_limited` | 429 | Too many requests; wait `Retry-After` seconds |
| `cap` | 429 | The service is full, or this account had 5 searches with no names today |
| `payments_unavailable` | 502 | The payment page did not answer; try again in a minute |
| `origin_unavailable` | 502 | The API did not answer; try again in a minute |

## Code: start, check status, get the result

Python (standard library only):

```python
import json, os, time, urllib.request, uuid

API, KEY = "https://api.namingfox.com/v1", os.environ["NAMINGFOX_KEY"]

def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method,
                                 data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json",
                                          "Idempotency-Key": str(uuid.uuid4()),
                                          "User-Agent": "my-app/1.0"})  # the default Python-urllib name gets 403
    return json.load(urllib.request.urlopen(req))

s = call("POST", "/searches", {"description": "A booking app for dog walkers in small towns.",
                                "rules": {"tlds": ["com"], "target": 5}})
while s["status"] == "running":
    time.sleep(10)
    s = call("GET", f"/searches/{s['id']}")
for n in s["names"]:
    print(n["domain"], n["score"], n["reasoning"])
```

JavaScript (Node 18+, save as `.mjs`):

```js
const API = "https://api.namingfox.com/v1";
const H = { Authorization: `Bearer ${process.env.NAMINGFOX_KEY}`, "Content-Type": "application/json" };

let s = await (await fetch(`${API}/searches`, {
  method: "POST", headers: { ...H, "Idempotency-Key": crypto.randomUUID() },
  body: JSON.stringify({ description: "A booking app for dog walkers in small towns.", rules: { tlds: ["com"], target: 5 } }),
})).json();
while (s.status === "running") {
  await new Promise(r => setTimeout(r, 10_000));
  s = await (await fetch(`${API}/searches/${s.id}`, { headers: H })).json();
}
console.log(s.names.map(n => `${n.domain} ${n.score}`));
```

## Files

| File | What it is |
|---|---|
| `README.md` | This guide |
| `openapi.json` | The API spec (copy of the live one, 2026-12-10) |
| `postman/NamingFox_API.postman_collection.json` | Postman collection: the 5 steps, plus prices, past searches, payment status |
| `scripts/build_collection.py` | Builds the Postman collection: `python3 scripts/build_collection.py` |
