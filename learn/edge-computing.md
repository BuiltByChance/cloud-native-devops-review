# 边缘计算，在请求到达源站前写一段判断

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/07-edge/README.md)　·　[独立练习](../practice/07-edge/README.md#try-c0604)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[Node.js、npm、模块和 import](basics/modules.md)　·　[对象、数组、循环、解构、map 与展开](basics/js-data.md)　·　[Promise、then、await 和错误处理](basics/async.md)

**需要时回看**　[CDN](cdn.md)　·　[FaaS](faas.md)

书目有中文与英文两个公开版本，还有会员专属内容。我们希望匿名读者重复访问时直接看到附近的副本，会员请求始终单独处理。把这段判断放到更靠近读者的节点运行，就是边缘计算的一种用法。

CDN 解决内容怎样分发的问题。边缘程序还可以校验路径、选择上游、改变响应等。把代码放到边缘能节省部分往返，若它每次还要跨地区查同一台数据库，慢的那段路依然存在。

## 从一次函数调用看清三个对象

在配套 `07-edge` 目录打开 `worker.mjs`。这是一个 JavaScript 模块。找到开头几行。

```js
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname !== "/books") return new Response("not found", {status:404});
    if (request.method !== "GET") return new Response("GET only", {status:405, headers:{Allow:"GET"}});
  }
};
```

这里只摘出两个提前返回的出口，补齐括号便于阅读。正常路径要继续读原文件。`export default` 把一个对象作为模块默认提供的内容。平台收到请求后调用它名为 fetch 的方法。`async` 允许在里面用 await 等待查询完成。

- `request` 代表进入节点的请求。`request.url` 是完整网址，`url.pathname` 只有路径。`!==` 是严格不相等。若竟然来查 `/other`，立刻返回 404，后面全都跳过。
- `env` 包含平台为函数提供的资源，称为绑定。本练习的 `env.ORIGIN` 是在测试文件里接好的一段本地程序，模拟源站。
- `new Response(正文, 选项)` 构造要交给调用方的结果。`status` 是状态码。405 的 `Allow` 头说明这里接受 GET。

## 谁可以共享

```js
const privateRequest = request.headers.has("Cookie") || request.headers.has("Authorization");
```

`has` 检查请求头是否存在，`||` 表示任意一项为真就成立。这一课采用保守策略，有这两种头之一就先走私有分支。程序用测试标志向模拟源站取内容，结果带 `private, no-store`，不会写入公共缓存。测试标志没有认证能力，真实服务仍须检查用户身份和权限。

## 让两次匿名请求走过三行代码

在原文件找到以下几行，先假设 key 指向英文书目。

```js
const cache = caches.default;
const hit = await cache.match(key);
if (hit) return respond(hit, "HIT", "public, max-age=0, s-maxage=60");
```

平台提供一个缓存接口，`match` 按键查找。第一次查不到时没有可返回的 Response，条件不成立。程序继续请求 `env.ORIGIN.fetch(key)`。回来的结果还得通过检查。

1. 状态码为 200，且没有 Set-Cookie 和 Vary。这次不尝试处理会因其他请求头而变化的响应。
2. 源站缓存声明恰好符合练习约定。`/^public, max-age=60$/` 是正则表达式，斜杠内的 `^` 与 `$` 在这里要求从开头到末尾匹配这一串。`!` 表示取反。这是窄范围练习，通用 HTTP 缓存要正确解析指令。
3. `await cache.put(key, res.clone())` 保存一份副本。响应正文像只能往前读的流，先复制才能一份进缓存、一份给读者。练习显式等到写完，再发下一次请求。

第二次来相同的匿名请求，`hit` 拿到响应，第三行直接返回。因此源站的调用计数不会增加。`respond` 是文件里自己定义的辅助函数，给返回副本加上 `X-Study-Cache` 便于看清走过哪个分支。

## 亲手验证 6 次请求为何只回源 4 次

用 Node.js 22 或 24，在该目录运行 `npm install` 和 `npm test`。Miniflare 是在本机运行 Worker 测试的工具。打开 `edge.test.mjs`，找到 `reads++`，它每到一次模拟源站就把 reads 加一。

| 请求顺序 | 分支 | 累计 reads |
| --- | --- | ---: |
| 匿名中文、带跟踪参数的匿名中文 | MISS、HIT | 1、1 |
| 匿名英文、带 Cookie 的英文 | MISS、BYPASS | 2、3 |
| 带 Authorization 的英文、匿名英文 | BYPASS、HIT | 4、4 |

最后一份内容必须还是 Blue Sea。只核对 HIT 不够，命中错误内容也会显示 HIT。测试还检查错误路径和 POST。这里只验证本机逻辑，真实网络里各地缓存可以不同。

<details>
<summary>改一个条件　把测试里源站的 Cache-Control 改成 no-store，会先在哪条断言失败？</summary>

第一条原本预期 MISS，实际会走 BYPASS。若六条期望一起改成 BYPASS，再把累计 reads 断言从 4 改为 6，应全部通过。恢复原文件后再次运行，确认最后又是 HIT 4。若见到的还是原结果，先查是否改错了文件，源站声明在测试文件里。

</details>

[Worker 请求入口](https://developers.cloudflare.com/workers/runtime-apis/handlers/fetch/)　·　[Cache API 的地域范围](https://developers.cloudflare.com/workers/runtime-apis/cache/)　·　[Miniflare 本地运行](https://developers.cloudflare.com/workers/testing/miniflare/get-started/)

## 换个情况，自己判断

边缘节点可以复用公开书目，会员却有个人收藏标记。应在处理流程的哪一步区分这两种请求？

- **A**　先返回共享副本，之后再决定它是否属于个人内容
- **B**　在查共享缓存前先分流，个性化内容走独立的处理路径
- **C**　只要都在边缘节点执行，相同路径的内容一定相同

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 公共内容可以复用。对会员请求要走相应的身份和数据处理路径，避免把个人信息混进共享副本。

**如果你选了 A**　一旦响应已经送出，事后检查无法纠正这次交付。

**如果你选了 C**　执行地点不决定返回内容。用户身份和语言等输入仍可能改变页面。

</details>

---

**继续动手**　[在边缘缓存不同语言的书目，隔离会员请求](../practice/07-edge/README.md)　·　[独立完成一道变式](../practice/07-edge/README.md#try-c0604)

**原始资料**　[AWS](https://aws.amazon.com/what-is/edge-computing/)　·　[developers.cloudflare.com](https://developers.cloudflare.com/workers/reference/how-workers-works/)

[← CDN](cdn.md)　·　[专题目录](README.md)
