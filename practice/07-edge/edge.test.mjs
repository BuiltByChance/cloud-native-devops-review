import { Miniflare } from "miniflare";
import assert from "node:assert/strict";

let reads = 0;
const mf = new Miniflare({
  host:"127.0.0.1", port:0, modules:true, scriptPath:"worker.mjs",
  compatibilityDate:"2025-06-01", cache:true,
  serviceBindings:{
    ORIGIN(request) {
      reads++;
      const lang = new URL(request.url).searchParams.get("lang");
      const body = request.headers.has("X-Mode") ? "member" : (lang === "en" ? "Blue Sea" : "蓝色海洋");
      return new Response(body, {headers:{"Cache-Control":"public, max-age=60"}});
    }
  }
});
try {
  for (const [query, headers, state, body] of [
    ["?lang=zh", {}, "MISS", "蓝色海洋"],
    ["?utm=x&lang=zh", {}, "HIT", "蓝色海洋"],
    ["?lang=en", {}, "MISS", "Blue Sea"],
    ["?lang=en", {Cookie:"demo=yes"}, "BYPASS", "member"],
    ["?lang=en", {Authorization:"Demo"}, "BYPASS", "member"],
    ["?lang=en", {}, "HIT", "Blue Sea"]
  ]) {
    const res = await mf.dispatchFetch("https://shelf.example/books" + query, {headers});
    const status = res.headers.get("X-Study-Cache");
    assert.equal(status, state);
    assert.equal(await res.text(), body);
    if (state === "BYPASS") assert.match(res.headers.get("Cache-Control"), /no-store/);
    console.log(query, state, reads);
  }
  assert.equal(reads, 4);
  assert.equal((await mf.dispatchFetch("https://shelf.example/books", {method:"POST"})).status,405);
  assert.equal((await mf.dispatchFetch("https://shelf.example/other")).status,404);
} finally {
  await mf.dispose();
}
