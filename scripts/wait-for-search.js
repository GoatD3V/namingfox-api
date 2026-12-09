// NamingFox: wait for a search to finish (Postman "Scripts > Post-response").
// Put it on POST /v1/searches and on GET /v1/searches/{search_id}.
//
// A search runs 1 to 9 minutes. POST /v1/searches answers 202 with an id at once. This script keeps
// asking GET /v1/searches/{id} every 10 seconds until status is "done" or "failed" (at most 12 minutes),
// then shows the names in Test Results and as a table in Body > Visualization.
// Send the request once and wait until the spinner stops. The request's Bearer token is reused.
const first = pm.response.json();
if (first.id) {                             // an error answer has no id: nothing to wait for
    pm.collectionVariables.set("search_id", first.id);
    const token = pm.request.auth.parameters().get("token");
    const url = "https://api.namingfox.com/v1/searches/" + first.id;
    const get = () => new Promise((ok, fail) => pm.sendRequest(
        { url, method: "GET", header: { Authorization: "Bearer " + token } },
        (err, res) => err ? fail(err) : ok(res.json())));
    const sleep = ms => new Promise(r => setTimeout(r, ms));

    (async () => {
        let s = first.names ? first : await get();
        for (let i = 0; s.status === "running" && i < 72; i++) {
            console.log(`still running: ${s.progress.elapsed_s} s, ${s.progress.good} good names so far`);
            await sleep(10000);
            s = await get();
        }
        pm.test(`Search ${s.id} is ${s.status}: ${s.names.length} names (credits used ${s.credits.used})`,
            () => pm.expect(s.status).to.eql("done"));
        s.names.forEach((n, i) => pm.test(`${i + 1}. ${n.domain}  score ${n.score}  (2nd ${n.second_opinion})`, () => {}));
        pm.visualizer.set(`
          <h3>Search {{id}}: {{status}}, {{names.length}} names</h3>
          <table border="1" cellpadding="6" style="border-collapse:collapse;font-family:sans-serif">
            <tr><th>Domain</th><th>Score</th><th>2nd opinion</th><th>Best fit</th><th>Est. value $</th><th>Registry</th></tr>
            {{#each names}}<tr><td><b>{{domain}}</b></td><td>{{score}}</td><td>{{second_opinion}}</td>
              <td>{{best_fit}}</td><td>{{estimated_value_usd}}</td><td>{{registry}}</td></tr>{{/each}}
          </table>`, s);
    })();
}
