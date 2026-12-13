# Serverless 让谁等请求，谁负责记住收藏

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/06-serverless/README.md)　·　[独立练习](../practice/06-serverless/README.md#try-c0601)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

**需要时回看**　[容器](container.md)

书目网站一天只有几十个人访问。原来你需要先开一台机器，启动一个程序，等待读者请求。凌晨没有读者，程序也一直占着机器。要是来了几百个读者，你还得决定什么时候加机器，怎样把请求分给它们。

**Serverless** 常译「无服务器」。服务器仍然存在。服务提供方接手了大部分机器准备、运行环境维护和按需分配能力的工作。你可以把一段要被调用的代码、一个由平台管理的数据库等组合起来。哪些能力按次、按时长、按存储量或按预留容量收费，取决于服务和配置。

## 跟着一次点击分两条路走

1. 打开书号 17。浏览器发出 `GET /books/17`。API 网关是接收请求的入口，把路径、方法等整理成数据。平台调用你写的函数，函数查到书名并返回。网关把结果发回浏览器。这类以函数为部署单位的服务叫 FaaS。
2. 点击「收藏」。浏览器里的 SDK，也就是平台提供的调用工具包，把带有身份的请求送到托管数据库。数据库按你写的访问规则作决定，保存数据。这类现成后端服务叫 BaaS。

上面是一个可选择的组合。配套把两部分分开演示，一边传入模拟网关事件，一边让模拟数据库真正判定读写。两边都不要求先买机器。

## 为什么不能写一个全局列表保存所有收藏

拿一段能在本机运行的 Python 模拟两个执行环境。保存为 `two.py`，执行 `python two.py`。

```python
def save(memory, user, book):
    memory[user] = book

a = {}
b = {}
save(a, "alice", "17")
print(a.get("alice"), b.get("alice"))
a = {}
print(a.get("alice"))
```

`{}` 建立空字典。`memory[user] = book` 以用户名为键，存下书号。函数第一次接到的 memory 指向 a，所以 a 改了，b 没变。`get` 找不到键时返回 `None`。第一行打印 `17 None`。最后给 a 换成空字典，模拟这个执行环境被替换，再查也得到 `None`。

平台有时复用旧执行环境，有时新建一个。新建时要准备运行时、加载代码等，首次调用可能多等一段时间，这叫冷启动。想让收藏跨环境、跨时间可用，要把它写进持久化存储，并检查谁有权读写。

## 交给平台之后你还要操心什么

- 请求慢。把网关、初始化、函数运行和数据库调用分别计时，确定哪一段耗时。
- 突发 100 个调用。检查函数并发上限，也要看数据库承受得了多少连接。
- 同一事件被再次投递。让同一收藏有稳定的标识，设计可安全重试的写入，避免重复扣费或发通知。
- 成本。从请求次数、运行时长、内存配置、数据读写和传输等逐项核对，设置预算告警。空闲时是否收费需要看具体服务条款。

<details>
<summary>练习　把本地字典换成执行环境里的临时文件，两个环境就能看到同一份数据了吗？</summary>

仍没有这个保证。不同实例通常有各自的临时存储，实例消失时内容也可能丢失。临时文件适合可重新生成的中间结果。要验证收藏是否保存，写入托管存储后用同一身份在另一个会话读取，再确认不同身份读不到。

</details>

[Lambda 执行环境与初始化](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtime-environment.html)

---

**继续动手**　[给书目做一个无服务器查询入口和受权限保护的个人书单](../practice/06-serverless/README.md)　·　[独立完成一道变式](../practice/06-serverless/README.md#try-c0601)

**原始资料**　[AWS](https://aws.amazon.com/what-is/serverless-computing/)

[← Ansible](ansible.md)　·　[专题目录](README.md)　·　[FaaS →](faas.md)
