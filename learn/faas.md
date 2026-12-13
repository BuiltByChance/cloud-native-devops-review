# FaaS 亲手把一次查书请求交给 Python 函数

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/06-serverless/README.md)　·　[独立练习](../practice/06-serverless/README.md#try-c0602)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

**需要时回看**　[Serverless](serverless.md)

把浏览器和云平台暂时拿开。你只有一个写着「方法 GET、书号 17」的数据包，怎样用它换回 `200` 和 `Blue Sea`？弄清这次普通函数调用，就能看懂平台替你接管的部分。

**Function as a Service** 指平台按触发条件调度你部署的函数。触发可以来自 HTTP 网关、消息或定时任务。函数到底收到什么，要读对应触发器规定的输入格式。本篇使用 AWS HTTP API 的 Lambda 代理集成，选择 payload 2.0。payload 是传进去的那份数据。这里只保留用到的字段。

## 1　先假装自己是网关

在配套 `06-serverless` 目录，紧挨 `handler.py` 新建 `call.py`。使用 Python 3，无需安装云端工具包。

```python
from handler import lambda_handler
import json

event = {
    "version": "2.0",
    "requestContext": {"http": {"method": "GET"}},
    "pathParameters": {"id": "17"}
}
reply = lambda_handler(event, None)
print(reply["statusCode"])
print(type(reply["body"]).__name__)
print(json.loads(reply["body"])["title"])
```

运行 `python call.py`，依次读到 `200`、`str`、`Blue Sea`。`from handler import lambda_handler` 表示从同目录的 handler.py 取出这个函数。`event` 是一层套一层的字典，读 `event["requestContext"]["http"]["method"]` 要从左向右逐层取，最终得到 GET。路径里读出来的书号是文本 `"17"`。

第二个参数 `context` 通常由平台提供调用信息，例如剩余运行时间。练习函数没用它，所以传 Python 表示「没有值」的 `None`。部署时用 `handler.lambda_handler` 标识入口，点前是模块名，点后是函数名。

## 2　在 handler.py 里给每个返回出口标上原因

```python
method = event.get("requestContext", {}).get("http", {}).get("method")
key = (event.get("pathParameters") or {}).get("id")
```

这两行从原文件不同位置摘出。`get("http", {})` 碰到缺失的键时给空字典，后面就还可以继续调用 get。第二行的括号让 `or` 先执行。若 pathParameters 是 None，改用空字典，最后拿到 None。这里假定收到的是网关约定的结构，不能靠这两行处理所有随意构造的数据类型。

| 检查顺序 | 代入一组输入 | 哪一步提前返回 |
| --- | --- | --- |
| 方法符合吗 | PUT 和 17 | `!= "GET"` 成立，405，并给出 Allow |
| 书号是短数字文本吗 | GET 和 abc | `isdigit()` 为假，400 |
| 书号确实存在吗 | GET 和 18 | 不在 BOOKS 中，404 |
| 都符合 | GET 和 17 | 取出字典里对应的书，200 |

条件里的 `not` 表示取反，`or` 表示任意一项成立就满足。若 `not isinstance(key, str)` 已经成立，后面的 `key.isascii()` 不会执行，因此 None 也能被安全拒绝。`isascii` 与 `isdigit` 一起使用，将这里的数字限定在普通 0 至 9。`len(key) > 8` 拒绝过长值。

## 3　看懂为什么还要把书变成字符串

在源码里找到 `answer`。它把状态码、头和响应正文组合成一个字典。外层字典交给网关，里面的 `body` 是用 `json.dumps` 把书的字典编码成的 JSON 文本。输出 `type(...).__name__` 时才会看到 str。客户端拿到文本后用 `json.loads` 解析回来，才能按字段名读 title。

若是直接给网关返回的结构错了，可能碰到网关层的失败。若是自己的函数走了 404 分支，先检查书号。看到「请求失败」时，第一步是区分谁给出的错误。

## 4　写一个小回归测试

在 call.py 末尾追加以下代码，重新执行。`assert` 要求条件为真，否则中断并报告错误。

```python
for value, expected in [("17", 200), ("18", 404), ("", 400), (None, 400)]:
    event["pathParameters"] = {"id": value}
    code = lambda_handler(event, None)["statusCode"]
    print(value, code)
    assert code == expected
```

`for` 每次从一对值里拆出书号和预期状态。四轮都通过后再跑 `python -m unittest -v`，检查仓库自带的六组场景。这里验证了代码和输入约定。真实网关路由、调用权限、并发、超时和日志还要在隔离的部署环境另外验收。

<details>
<summary>独立改写　加入书号 18，标题叫 Red Sun。哪些预期要一起更新？为什么 018 仍查不到？</summary>

在 handler.py 定义 BOOKS 之后增加 `BOOKS["18"] = {"id": 18, "title": "Red Sun"}`。把原有 18 的「查无此书」用例换成一个确实不存在的书号，例如 19。另为 18 检查状态 200 及书名 Red Sun。原单元测试把所有成功标题都断言成 Blue Sea，也需要按书号区分。`"018"` 可以通过数字格式检查，但它和 `"18"` 是不同的字符串键。

</details>

[Python 处理函数](https://docs.aws.amazon.com/lambda/latest/dg/python-handler.html)　·　[HTTP API 事件与返回结构](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-develop-integrations-lambda.html)

## 换个情况，自己判断

本章 Python 函数返回的 reply 是字典，但 reply&#91;"body"&#93; 是一段 JSON 文字。该怎样得到书名字段？

- **A**　直接把字符串当字典，读 reply&#91;"body"&#93;&#91;"title"&#93;
- **B**　json.loads(reply&#91;"body"&#93;)&#91;"title"&#93;
- **C**　先对 body 再做一次 json.dumps 就能直接访问字段

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 先把字符串解析为 Python 数据对象，再按字段名访问字典。外层与里层的类型可以不同。

**如果你选了 A**　本例 body 仍是字符串。普通字符串不能拿字段名作为字符下标。

**如果你选了 C**　dumps 的方向是把对象编码成 JSON 文本。这里需要从文本还原对象。

</details>

---

**继续动手**　[给书目做一个无服务器查询入口和受权限保护的个人书单](../practice/06-serverless/README.md)　·　[独立完成一道变式](../practice/06-serverless/README.md#try-c0602)

**原始资料**　[AWS 文档 · 1](https://docs.aws.amazon.com/lambda/latest/dg/welcome.html)　·　[AWS 文档 · 2](https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html)

[← Serverless](serverless.md)　·　[专题目录](README.md)　·　[BaaS →](baas.md)
