# CDN 为什么第二次访问快了，换个语言又慢了

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/07-edge/README.md)　·　[独立练习](../practice/07-edge/README.md#try-c0605)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[Node.js、npm、模块和 import](basics/modules.md)　·　[对象、数组、循环、解构、map 与展开](basics/js-data.md)　·　[Promise、then、await 和错误处理](basics/async.md)

**需要时回看**　[Serverless](serverless.md)

网站把所有书目放在一台服务器上。远处的读者每次访问都要经过较长的网络路径。如果出版社更新不频繁，能不能先把公开书目的一份副本放到读者附近，后面的人就近拿？

**内容分发网络**（CDN）在多个地点设置节点，接入请求并按规则提供内容。保存原始内容或生成结果的服务叫**源站**。节点向它索取内容叫回源。具体将你送到哪个节点，还会受到网络、调度策略等影响。

## 第一次、第二次、第三次分别发生什么

假设同一个节点先前没有存书目，成功的公共响应可保存 60 秒，只有 `lang` 会改变书名。先在纸上画两格，一格给中文，一格给英文。

| 时间 | 请求 | 查哪格 | 发生什么 |
| --- | --- | --- | --- |
| 0 秒 | /books?lang=zh | 中文 | 空的，回源，写入「蓝色海洋」 |
| 5 秒 | /books?lang=zh&utm=x | 中文 | 已有可用副本，直接给读者 |
| 8 秒 | /books?lang=en | 英文 | 英文格是空的，回源，写入 Blue Sea |
| 9 秒 | 有会员信息的英文请求 | 两格都不用 | 交给专门的处理路径 |
| 10 秒 | 匿名英文请求 | 英文 | 仍返回 Blue Sea |

用来寻找同一份副本的标识叫**缓存键**。找到可用副本叫 HIT，需要去取叫 MISS。有意跳过共享缓存叫 BYPASS。这些是练习里的标记，实际产品给出的状态名可能不同。

## 在浏览器控制台亲手造三个键

```js
function key(path) {
  const url = new URL(path, "https://shelf.example");
  const lang = url.searchParams.get("lang") === "en" ? "en" : "zh";
  return url.origin + "/books?lang=" + lang;
}
console.log(key("/books?lang=zh"));
console.log(key("/books?utm=x&lang=zh"));
console.log(key("/books?lang=en"));
```

`new URL` 根据第二个参数把相对路径补成可解析的网址。它只解析，没有访问这个域名。`?` 后是查询参数，`&` 分开不同参数。`get("lang")` 只取语言值。表达式 `条件 ? 真时的值 : 假时的值` 在语言等于 en 时取 en，其他值走默认中文。字符串里的问号只是网址的一部分。`origin` 在本例中是协议加主机名。

前两次都会打印 `https://shelf.example/books?lang=zh`，第三次结尾为 en。若无差别使用原始网址，同一个中文内容可能会因为任意跟踪参数反复回源。若只用路径，中文内容可能直接交给英文读者。这里有个前提，入口已单独检查只处理 `/books`。

## 超过 60 秒会怎样

假设响应在第 0 秒才变新且未提前被清理。到 61 秒，不能再只按那份 60 秒的新鲜期直接认定可用。节点可能重新取内容，也可能带上原副本的标识去问源站有没有变。若返回 304，表示可复用已有正文。具体还要看重新验证及允许提供过期内容的规则。不同节点里的副本也可能建立在不同时间。

<details>
<summary>练习　书目新增币种，人民币与美元显示价格不同，只在网址里加 currency 够吗？</summary>

还要让生成结果的源站收到经过确认的币种，并把同一币种放进缓存键。用「中文人民币、中文美元、再次中文人民币」连续访问，期望先两次 MISS 再一次 HIT，并且价格显示正确。若价格还取决于会员身份，优先绕过共享缓存。不能只追求命中次数。

</details>

[HTTP 缓存与新鲜度](https://www.rfc-editor.org/rfc/rfc9111.html#section-4.2)

## 换个情况，自己判断

同一公开网址会按语言返回中英文版本。只用路径作共享缓存键，先来的是英文请求。中文读者可能看到什么？

- **A**　一定是中文，因为缓存每次命中都会重新读取源站内容
- **B**　只要把过期时间调短，就能保证两种语言绝不混用
- **C**　可能误收到英文副本，需要让有效语言参与缓存区分

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 C。** 同一路径对应两份不同内容。可以按选定语言区分路径或按服务支持的规则区分缓存键。

**如果你选了 A**　缓存命中可能直接返回已有副本。此时源站没有机会再选一次语言。

**如果你选了 B**　缩短保留时间仍会留下复用错误副本的窗口，根因在于键没有区分内容。

</details>

---

**继续动手**　[在边缘缓存不同语言的书目，隔离会员请求](../practice/07-edge/README.md)　·　[独立完成一道变式](../practice/07-edge/README.md#try-c0605)

**原始资料**　[AWS 文档 · 1](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Introduction.html)　·　[AWS 文档 · 2](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/understanding-the-cache-key.html)

[← BaaS](baas.md)　·　[专题目录](README.md)　·　[边缘计算 →](edge-computing.md)
