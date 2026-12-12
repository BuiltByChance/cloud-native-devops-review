export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname !== "/books") return new Response("not found", {status:404});
    if (request.method !== "GET") return new Response("GET only", {status:405, headers:{Allow:"GET"}});
    const lang = url.searchParams.get("lang") === "en" ? "en" : "zh";
    const privateRequest = request.headers.has("Cookie") || request.headers.has("Authorization");
    const key = new Request(new URL("/books?lang=" + lang, url.origin));
    const respond = (res, label, cacheControl) => {
      const copy = new Response(res.body, res);
      copy.headers.set("X-Study-Cache", label);
      copy.headers.set("Cache-Control", cacheControl);
      return copy;
    };
    // 这里只演示旁路。不会将真实身份数据转交给模拟上游。
    if (privateRequest) {
      const response = await env.ORIGIN.fetch(key.url, {headers:{"X-Mode":"private"}});
      return respond(response, "BYPASS", "private, no-store");
    }
    const cache = caches.default;
    const hit = await cache.match(key);
    if (hit) return respond(hit, "HIT", "public, max-age=0, s-maxage=60");
    const res = await env.ORIGIN.fetch(key);
    const policy = res.headers.get("Cache-Control") || "";
    if (res.status !== 200 || res.headers.has("Set-Cookie") ||
        !/^public, max-age=60$/.test(policy) || res.headers.has("Vary")) {
      return respond(res, "BYPASS", "no-store");
    }
    await cache.put(key, res.clone());
    return respond(res, "MISS", "public, max-age=0, s-maxage=60");
  }
};
