# 06　给书目做一个无服务器查询入口和受权限保护的个人书单

[← 上一章](../05-iac/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-06)　·　[下一章 →](../07-edge/README.md)

**验收目标**　能实现 HTTP API 的 Lambda 事件处理器，给客户端直连的托管数据编写访问规则，并用三种身份做正反测试。

**部分实测**　Python 事件处理器 6 组输入，Firestore 官方模拟器和 Firebase 规则测试 SDK。未创建 AWS 或 Firebase 云资源，未验证生产 IAM、冷启动、配额或计费

<details>
<summary>本章文件 · 6 份</summary>

- [firebase.json](firebase.json)
- [firestore.rules](firestore.rules)
- [handler.py](handler.py)
- [package.json](package.json)
- [rules.test.mjs](rules.test.mjs)
- [test_handler.py](test_handler.py)

</details>

## 先拆职责

<a id="learn-c0601"></a><a id="learn-c0602"></a>

**先读懂这一步**　[Serverless](../../learn/serverless.md)　·　[FaaS](../../learn/faas.md)

<details>
<summary>先修回顾与原始资料 · Serverless / FaaS</summary>

**Serverless（无服务器）**　平台承担底层服务器供应、容量调度与部分运行维护，开发者围绕托管服务或代码单元交付功能。具体计费与伸缩规则视产品而定。

[AWS](https://aws.amazon.com/what-is/serverless-computing/)　·　[独立练习](#try-c0601)

**FaaS（Function as a Service）**　以函数作为部署执行单元，平台按事件调用用户代码，负责安排执行环境和伸缩。调用可能重试，运行环境也可能被回收或复用。

[AWS 文档 · 1](https://docs.aws.amazon.com/lambda/latest/dg/welcome.html)　·　[AWS 文档 · 2](https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html)　·　[独立练习](#try-c0602)

</details>

同一套应用里，可以让一次函数调用完成公共书目查询，并让用户通过 SDK 直接维护私人收藏。Serverless 把许多机器、调度与扩缩容操作交给平台。应用仍需定义触发条件、权限、依赖、持久化、超时与成本上限。FaaS 适合事件驱动的可部署函数。BaaS 提供现成的后端能力，例如托管数据库与身份集成。下面两个实验独立运行，刻意分开验证接口和访问控制。

## A　把 HTTP 请求还原成函数输入

选 API Gateway HTTP API 的 Lambda 代理集成，使用 payload 2.0 结构。路由约定为 `GET /books/{id}`。Python 文件名是 handler.py，函数名 lambda_handler，所以平台处理器名应为 `handler.lambda_handler`。函数从 `requestContext.http.method` 取方法，从 pathParameters 取路径参数。返回数字状态码、响应头和字符串 body。

**[handler.py](handler.py)**

```python
import json

BOOKS = {"17": {"id":17, "title":"Blue Sea"}}

def answer(status, data):
    return {"statusCode":status, "headers":{"content-type":"application/json",
            "cache-control":"no-store"}, "body":json.dumps(data, ensure_ascii=False)}

def lambda_handler(event, context):
    method = event.get("requestContext", {}).get("http", {}).get("method")
    if method != "GET":
        result = answer(405, {"error":"GET only"})
        result["headers"]["allow"] = "GET"
        return result
    key = (event.get("pathParameters") or {}).get("id")
    if not isinstance(key, str) or not key.isascii() or not key.isdigit() or len(key) > 8:
        return answer(400, {"error":"invalid id"})
    if key not in BOOKS:
        return answer(404, {"error":"unknown book"})
    return answer(200, BOOKS[key])
```

**[test_handler.py](test_handler.py)**

```python
import json
import unittest
from handler import lambda_handler

class TestEndpoint(unittest.TestCase):
    def test_gateway_payload_v2(self):
        for key, verb, expected in [
            ("17","GET",200), ("abc","GET",400), ("18","GET",404),
            (None,"GET",400), ("17","PUT",405), ("17","GET",200)
        ]:
            event = {"version":"2.0","requestContext":{"http":{"method":verb}},
                     "pathParameters":{"id":key} if key is not None else None}
            response = lambda_handler(event, None)
            self.assertEqual(expected, response["statusCode"])
            body = json.loads(response["body"])
            if expected == 200:
                self.assertEqual("Blue Sea", body["title"])
            else:
                self.assertIn("error", body)

if __name__ == "__main__":
    unittest.main()
```

在本章目录执行 `python -m unittest -v`，应看到一个测试方法通过。方法内分别覆盖有效书号、非法书号、不存在、缺参数、错误方法以及重复有效请求。把查询改成 POST 仍不能直接假设客户端参数有效，先写新的输入契约及验证分支。若事件来自其他网关类型，字段布局可能不同。

**如何接入真实服务**　先在隔离项目中创建兼容 Python 运行时的函数，部署包根目录放 handler.py，设置上述处理器。只授予实际需要的权限。用测试事件验证返回值，再创建 HTTP API 路由并指向该函数，明确 payload 版本和调用授权，设置超时、限流与日志策略。用实际 API 路径验证状态。测试完在云控制台清理自己创建的资源并核对费用。这里没有执行云端步骤。

模块级常量适合保存只读样例或复用连接。一次调用结束后环境可能被复用，也可能销毁。不要把上一位用户的身份、订单或可变会话放进全局变量。异步来源还要根据各触发器的重试约定设计幂等写入。

## B　验证个人书单的权限与格式

<a id="learn-c0603"></a>

**先读懂这一步**　[BaaS](../../learn/baas.md)

<details>
<summary>先修回顾与原始资料 · BaaS</summary>

**BaaS（Backend as a Service）**　托管平台通过 SDK 或 API 直接提供认证、数据库、对象存储等后端能力。应用配置数据模型与访问规则，必要时再补充自定义服务。

[firebase.google.com · 1](https://firebase.google.com/docs/build)　·　[firebase.google.com · 2](https://firebase.google.com/docs/firestore/security/get-started)　·　[独立练习](#try-c0603)

</details>

读取路径设计为 `readers/{reader}/saved/{book}`。用户身份来自规则中的 request.auth，不能相信客户端传入的任意 owner 字段。只有身份匹配的人可以读写自己的文档，写入后完整数据必须只有 title、done 两项，并且类型与长度符合要求。

**[firestore.rules](firestore.rules)**

```rules
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /readers/{reader}/saved/{book} {
      function own() {
        return request.auth != null && request.auth.uid == reader;
      }
      function valid() {
        let value = request.resource.data;
        return value.keys().hasOnly(['title', 'done'])
          && value.title is string && value.title.size() > 0 && value.title.size() <= 60
          && value.done is bool;
      }
      allow get, list, delete: if own();
      allow create, update: if own() && valid();
    }
  }
}
```

准备 Node 22 或 24、Java 21 和 Firebase CLI。当前目录的 [firebase.json](firebase.json) 固定了本地模拟器地址，项目 ID 用 demo- 前缀。先安装测试包，再启动专用空模拟器。

```sh
npm install
firebase emulators:start --project demo-reader-lab --only firestore
```

另开终端在本章目录执行 `npm test`。本次实测直接启动同一官方模拟器发行包，测试程序加载本地规则。测试结束会删除它创建的练习文档，关闭模拟器可用 Ctrl+C。避免与其他运行中的练习共用该项目 ID。

**[rules.test.mjs](rules.test.mjs)**

```js
import { readFile } from "node:fs/promises";
import { initializeTestEnvironment, assertSucceeds, assertFails } from "@firebase/rules-unit-testing";
import { doc, getDoc, setDoc, deleteDoc, updateDoc, setLogLevel } from "firebase/firestore";
import assert from "node:assert/strict";

setLogLevel("silent");
const env = await initializeTestEnvironment({
  projectId: "demo-reader-lab",
  firestore: {
    host: "127.0.0.1", port: 8428, rules: await readFile("firestore.rules", "utf8")
  }
});
try {
  const path = "readers/alice/saved/17";
  const alice = doc(env.authenticatedContext("alice").firestore(), path);
  const bob = doc(env.authenticatedContext("bob").firestore(), path);
  const guest = doc(env.unauthenticatedContext().firestore(), path);
  await assertSucceeds(setDoc(alice, {title:"Blue Sea", done:false}));
  await assertSucceeds(updateDoc(alice, {done:true}));
  await assertFails(updateDoc(alice, {done:"true"}));
  await assertFails(updateDoc(alice, {role:"manager"}));
  await assertFails(getDoc(guest));
  await assertFails(getDoc(bob));
  await assertFails(deleteDoc(bob));
  const snap = await assertSucceeds(getDoc(alice));
  assert.deepEqual(snap.data(), {title:"Blue Sea", done:true});
  await assertSucceeds(deleteDoc(alice));
  console.log("owner write/update/read/delete OK, invalid fields and foreign access denied");
} finally {
  await env.cleanup();
}
```

| 发起者 | 操作 | 期望 |
| --- | --- | --- |
| Alice | 创建收藏并把 done 改为布尔值 true | 成功 |
| Alice | 将 done 改成字符串或追加 role | 拒绝，原值不变 |
| Bob | 读取或删除 Alice 的收藏 | 拒绝 |
| 匿名者 | 读取收藏 | 拒绝 |
| Alice | 再读确认原值，删除收藏 | 成功 |

`request.resource.data` 在更新时代表合并后的目标文档，所以可以只修改 done 而仍校验 title。规则会判断整个查询是否允许，查询本身必须保证只会返回授权数据。服务端管理 SDK 的权限模型也与这里的客户端 SDK 不同，要为服务身份配置 IAM。

## 独立验收

新增可选字段 rating，只允许 1 到 5 的整数。既要调整 hasOnly 白名单，也要在字段存在时校验类型和范围。补四组测试，分别覆盖省略、5、0、字符串 "5"。添加它以后，Bob 仍不可写 Alice 的文档。再把函数输入改成空的 pathParameters，确认返回 400，且下一位用户的正常查询照常成功。

[Lambda 处理器](https://docs.aws.amazon.com/lambda/latest/dg/python-handler.html) · [网关事件格式](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-develop-integrations-lambda.html) · [Lambda 实践](https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html) · [Firestore 规则测试](https://firebase.google.com/docs/firestore/security/test-rules-emulator) · [规则单元测试](https://firebase.google.com/docs/rules/unit-tests)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-c0601"></a>

### Serverless（无服务器）

把读书功能拆为自己的处理器、托管数据库能力和资源访问策略，列出平台负责什么。

<details>
<summary>核对做法与结果</summary>

平台可管理执行环境、扩缩和部分运维。自己仍负责业务错误、访问规则、超时重试与费用边界。明确可丢弃的内存缓存和必须持久化的书单记录。

[回看讲解](#learn-c0601)

</details>

<a id="try-c0602"></a>

### FaaS（Function as a Service）

为 Lambda 入口构造方法错误、非数字编号、未知书号和 17 四个 HTTP API 事件。

<details>
<summary>核对做法与结果</summary>

按 requestContext.http.method 和 pathParameters.id 组装。结果依次 405、400、404、200。检查 body 是序列化字符串，405 有 Allow。直接调用函数只覆盖处理器层。

[回看讲解](#learn-c0602)

</details>

<a id="try-c0603"></a>

### BaaS（Backend as a Service）

在 Firestore 规则模拟器里用本人、他人和未登录三个身份写同一份收藏，再加一个额外字段。

<details>
<summary>核对做法与结果</summary>

本人且格式正确才可写，其他身份拒绝，额外字段拒绝。检查 request.resource.data 表示更新后的完整资源。受信任的管理员 SDK 与客户端安全规则的权限路径要分开验证。

[回看讲解](#learn-c0603)

</details>

---

[← 上一章](../05-iac/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-06)　·　[下一章 →](../07-edge/README.md)
