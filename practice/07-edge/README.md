# 07　在边缘缓存不同语言的书目，隔离会员请求

[← 上一章](../06-serverless/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-07)

**验收目标**　能设计缓存键和绕过条件，写出边缘请求处理程序，用响应与回源次数证明公共缓存没有混入会员结果。

**部分实测**　Node 24、Miniflare 4、Workers Cache API 和本地上游绑定。6 次 GET、4 次回源，另验收 404 与 405。未在真实边缘节点部署或测量跨地区延迟

<details>
<summary>本章文件 · 3 份</summary>

- [edge.test.mjs](edge.test.mjs)
- [package.json](package.json)
- [worker.mjs](worker.mjs)

</details>

<a id="learn-c0604"></a><a id="learn-c0605"></a>

**先读懂这一步**　[边缘计算](../../learn/edge-computing.md)　·　[CDN](../../learn/cdn.md)

<details>
<summary>先修回顾与原始资料 · 边缘计算 / CDN</summary>

**边缘计算（Edge Computing）**　在靠近用户或数据产生位置的节点执行部分计算，减少到中心区域的往返。适合短路径判断、响应改写或局部处理。

[AWS](https://aws.amazon.com/what-is/edge-computing/)　·　[developers.cloudflare.com](https://developers.cloudflare.com/workers/reference/how-workers-works/)　·　[独立练习](#try-c0604)

**CDN（Content Delivery Network）**　通过分布式边缘节点交付内容。满足缓存条件的请求命中可用副本后就近返回，未命中则按配置访问上级缓存或源站。

[AWS 文档 · 1](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Introduction.html)　·　[AWS 文档 · 2](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/understanding-the-cache-key.html)　·　[独立练习](#try-c0605)

</details>

## 先决定什么能共享

CDN 把可共享内容放在靠近用户的节点。边缘计算进一步允许在请求经过节点时运行逻辑。本章先做一个假设，公共书目的内容只随语言变化，跟踪参数 utm 不影响结果，带 Cookie 或 Authorization 的请求全部绕过共享缓存。若以后价格因地区、货币或身份不同，原策略就得重新审查。

这里有两种不同的「键」。访问的原始 URL 可能带有无关参数，Worker 只把影响公共内容的部分带到上游并用于查缓存。先明确产品含义，再决定哪些参数能被忽略。来源站若实际会按其他请求头变化，漏掉一个维度就可能返回错误内容。

## 在本地 Workers 运行时验证

在本章目录使用 Node 22 或 24，执行以下命令。本例用本地服务绑定模拟上游，所有测试数据都是虚构的。无需账号、域名或云端写入。

```sh
npm install
npm test
```

**[worker.mjs](worker.mjs)**

```js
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
```

从入口读起。先拒绝未知路径和写方法，再把语言收敛到 en 或 zh。只要带身份相关头，就直接走专用分支并标记 private、no-store。为了演示这里用 X-Mode 表示不同的响应，不转发真实身份数据。它不提供认证能力，真实系统仍需验证调用者。

公共请求先查 `caches.default`。未命中才向绑定的 ORIGIN 发请求。只接受符合演示协议的成功响应，若有 Set-Cookie、Vary 或缓存声明不合约定，就直接绕过。`res.clone()` 让缓存写入与返回各自消费一份响应体。这个测试把写入纳入等待以获得确定时序。实际边缘程序若改为后台写入，要重新评估并发回源和失败处理。

**[edge.test.mjs](edge.test.mjs)**

```js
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
```

## 逐项核对

| 请求 | 判定 | 回源累计 | 期望内容 |
| --- | --- | --- | --- |
| zh | MISS | 1 | 蓝色海洋 |
| zh 加 utm | HIT | 1 | 蓝色海洋 |
| en | MISS | 2 | Blue Sea |
| en 加 Cookie | BYPASS | 3 | member |
| en 加 Authorization | BYPASS | 4 | member |
| 再次匿名 en | HIT | 4 | Blue Sea |

匿名可缓存请求有 4 次，命中 2 次，按这一定义命中率 50%。按全部 GET 统计则为 2/6。指标命名要写清分母。脚本自定义的 X-Study-Cache 只表示本章代码分支，与托管网络返回的真实状态头要区分。最后一行能检查会员数据是否污染公共缓存。

**时效**　写入时使用上游的 60 秒策略。返回时要求浏览器立即重新验证，给共享缓存设置单独的 s-maxage。边缘节点的 Cache API 有地域性，一处写入或删除不能自动推断所有地区均已更新。真实发布可考虑版本化路径、受控清除和源站验证。

## 改写与排错

给上游增加地区参数。让同一语言在两个地区返回不同的介绍，先观察现有键导致的串用，再把校验过的地区同时加入上游请求与缓存键。给一个响应加 Set-Cookie，检查重复访问仍然为 BYPASS。若始终没有命中，确认请求完全同键，运行时缓存已启用，写入被等待，且响应符合当前明确的缓存协议。若要部署，需要给 ORIGIN 配置真实的服务绑定，不能把测试中的 member 逻辑当成权限系统。

[Miniflare](https://developers.cloudflare.com/workers/testing/miniflare/get-started/) · [Cache API](https://developers.cloudflare.com/workers/runtime-apis/cache/) · [Workers 执行模型](https://developers.cloudflare.com/workers/reference/how-workers-works/) · [CloudFront 缓存键设计](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/understanding-the-cache-key.html)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-c0604"></a>

### 边缘计算（Edge Computing）

在边缘函数里给 /books 加一个语言维度，同一用户带身份头时不得命中匿名结果。

<details>
<summary>核对做法与结果</summary>

把允许的语言归一化并纳入请求键。带 Cookie 或 Authorization 的请求绕过共享缓存，响应标成 private, no-store。通过 X-Study-Cache 和回源计数验证，别只看 HTTP 200。

[回看讲解](#learn-c0604)

</details>

<a id="try-c0605"></a>

### CDN（Content Delivery Network）

依次请求匿名中文、匿名中文、匿名英文、带身份的中文。预测缓存轨迹和回源次数。

<details>
<summary>核对做法与结果</summary>

在同一空缓存且源响应满足本例存储条件时，顺序是 MISS、HIT、MISS、BYPASS，回源三次。有 Set-Cookie、未知 Vary 或错误响应应额外绕过。各边缘节点可能独立缓存。

[回看讲解](#learn-c0605)

</details>

---

[← 上一章](../06-serverless/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-07)
