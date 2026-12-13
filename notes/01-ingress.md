# 01　一个域名背后的服务器

[目录](../README.md)　·　[本章自测](../quiz.md#test-01)　·　[下一章 →](02-containers.md)

> 同一个站点的首页正常、接口却返回 502，应该沿着哪几段查？

<a id="term-01"></a>

## Web 服务器（Web Server）

**第一次学**　[Web 服务器怎样从一个地址找到磁盘上的文件](https://github.com/BuiltByChance/distributed-services-practice/blob/main/learn/web-server.md)

**边做边看**　[11.05　NGINX 同时提供静态首页和双副本反向代理](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/05-nginx/README.md#learn-c0101)　·　[独立练习与参考解法](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/05-nginx/README.md#try-c0101)

在网络上接收 HTTP 请求并返回响应的软件，也可指承载它的机器。既能直接提供静态文件，也能把动态请求交给其他程序。

**例子**　请求 `/logo.svg` 时读取磁盘文件，请求 `/books` 时把请求交给查数据库的应用。两个响应共享外部域名。

**辨析**　静态文件可用只说明对应访问路径正常。动态请求还依赖上游服务、网络和数据源。

**合上笔记想一想**　为什么首页加载成功不足以证明查询接口正常？

原始资料　[MDN](https://developer.mozilla.org/en-US/docs/Learn_web_development/Howto/Web_mechanics/What_is_a_web_server)

<a id="term-02"></a>

## NGINX（Nginx）

**第一次学**　[NGINX 从只回一句话，做到同一端口既能打开网页又能查库存](https://github.com/BuiltByChance/distributed-services-practice/blob/main/learn/nginx.md)

**边做边看**　[11.05　NGINX 同时提供静态首页和双副本反向代理](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/05-nginx/README.md#learn-c0102)　·　[独立练习与参考解法](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/05-nginx/README.md#try-c0102)

主进程管理配置与工作进程，工作进程以事件驱动方式处理连接。HTTP 配置可按主机与路径选择文件服务、代理等行为。

**例子**　同一个 server 内让 `location /images/` 读取文件，`location /api/` 用 proxy_pass 交给应用。修改后先用 `nginx -t` 检查再平滑重载。

**辨析**　语法检查通过不代表目标可达。还要比较请求匹配的配置、转发后的 URI 和上游日志。

**合上笔记想一想**　配置检查成功而接口仍然 404，接下来要对照哪两条路径？

原始资料　[nginx.org](https://nginx.org/en/docs/beginners_guide.html)

<a id="term-03"></a>

## 反向代理（Reverse Proxy）

**第一次学**　[反向代理为什么可以让浏览器访问 8416，实际查书的却是 8411](https://github.com/BuiltByChance/distributed-services-practice/blob/main/learn/reverse-proxy.md)

**边做边看**　[11.05　NGINX 同时提供静态首页和双副本反向代理](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/05-nginx/README.md#learn-c0103)　·　[独立练习与参考解法](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/05-nginx/README.md#try-c0103)

代理代表服务端接收外部请求，选定上游后转发，再把响应送回客户端。它可以统一处理 TLS、路由、缓冲与头部传递。

**例子**　在普通前缀 `location /api/` 下，`proxy_pass http://app/;` 将 `/api/books` 转为 `/books`。若写 `proxy_pass http://app;`，原请求路径通常保留。

**辨析**　有无 URI 会改变前缀替换规则。正则 location、变量或 rewrite 另有约束，不能只凭尾斜杠套用结论。

**合上笔记想一想**　后端只接受 /books，普通 /api/ 前缀代理怎样去掉这段前缀？

原始资料　[nginx.org](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_pass)

<a id="term-04"></a>

## 负载均衡（Load Balancing）

**第一次学**　[负载均衡把 12 次查询分给 A、B，怎样知道它真的生效](https://github.com/BuiltByChance/distributed-services-practice/blob/main/learn/load-balancing.md)

**边做边看**　[11.05　NGINX 同时提供静态首页和双副本反向代理](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/05-nginx/README.md#learn-c0104)　·　[独立练习与参考解法](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/05-nginx/README.md#try-c0104)

在多个可用实例之间分配流量。可按轮询、权重或活跃连接等选择上游，目的在于分担处理压力并容纳实例变化。

**例子**　在稳定、无故障的加权轮询中，A 的权重为 2、B 为 1，长期请求数大约是二比一。若请求耗时差异很大，需再看连接和延迟。

**辨析**　请求数相近不保证负载一致。会话若只存在单机，切换副本还会丢失上下文。

**合上笔记想一想**　为什么平均分配请求后，某个副本仍可能比另一个繁忙？

原始资料　[nginx.org](https://nginx.org/en/docs/http/load_balancing.html)

<a id="term-05"></a>

## Caddy

**第一次学**　[Caddy 用两个 handle 分清静态文件和要转发的库存](https://github.com/BuiltByChance/distributed-services-practice/blob/main/learn/caddy.md)

**边做边看**　[11.06　Caddy 用互斥的处理分支划分静态文件和 API](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/06-caddy/README.md#learn-c0105)　·　[独立练习与参考解法](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/06-caddy/README.md#try-c0105)

支持自动 HTTPS 的 Web 服务器。为符合条件的站点管理证书和续期，并通常建立从 HTTP 到 HTTPS 的重定向。

**例子**　站点配置写入可公开验证的域名和 `reverse_proxy localhost:8080`，Caddy 对外处理加密连接，应用监听本地端口。

**辨析**　自动化仍依赖域名解析、验证方式、网络条件与证书存储。内部域名使用本地签发时，客户端也要信任相应根证书。

**合上笔记想一想**　为什么站点有证书，另一台设备却仍提示不受信任？

原始资料　[caddyserver.com](https://caddyserver.com/docs/automatic-https)

<a id="term-06"></a>

## LiteSpeed Web Server

**第一次学**　[LiteSpeed Web Server 怎样把一个网站里的 /stock/ 交给后端](https://github.com/BuiltByChance/distributed-services-practice/blob/main/learn/litespeed.md)

**边做边看**　[11.07　LiteSpeed Web Server 给练习虚拟主机接入库存后端](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/07-litespeed/README.md#learn-c0106)　·　[独立练习与参考解法](https://github.com/BuiltByChance/distributed-services-practice/blob/main/practice/07-litespeed/README.md#try-c0106)

面向网站托管的 Web 服务器，商业版提供与 Apache 配置兼容的能力，可配合 PHP 处理器、控制面板和页面缓存工作。

**例子**　迁移现有 PHP 站点时，分别检查重写后的文章地址、动态脚本执行和登录后的个性化页面，再测试匿名页缓存。

**辨析**　LiteSpeed Web Server 与 OpenLiteSpeed 在配置和功能上有差别。迁移前要按具体版本核对兼容范围。

**合上笔记想一想**　为何迁移成功不能只用一个匿名静态首页验收？

原始资料　[docs.litespeedtech.com · 1](https://docs.litespeedtech.com/lsws/) · [docs.litespeedtech.com · 2](https://docs.litespeedtech.com/)

## 串联练习

回到本章开头的问题，先画出或口述你的处理步骤。

<details>
<summary>对照一个具体场景</summary>

为书目站画出浏览器、入口服务器、两个应用副本。静态首页由入口直接返回，/api/ 转给后端。若只有接口失败，先比较入口日志的上游地址与耗时，再核对后端健康状态、端口和实际收到的路径。

</details>

[目录](../README.md)　·　[本章自测](../quiz.md#test-01)　·　[下一章 →](02-containers.md)
