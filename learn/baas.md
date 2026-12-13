# BaaS 让读者自己保存书单，谁来拒绝越权和错误数据

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/06-serverless/README.md)　·　[独立练习](../practice/06-serverless/README.md#try-c0603)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[Node.js、npm、模块和 import](basics/modules.md)　·　[对象、数组、循环、解构、map 与展开](basics/js-data.md)　·　[Promise、then、await 和错误处理](basics/async.md)

**需要时回看**　[Serverless](serverless.md)

Alice 把《Blue Sea》加入收藏。你希望她下次能从手机看见，其他读者看不到，她自己也不能把「读完了吗」保存成任意文字。

**Backend as a Service** 提供可以直接调用的后端能力，例如身份认证、数据库、文件存储。这里选 Firebase 中的 Cloud Firestore。前端使用提供方的 SDK 发请求，服务端根据规则判定是否允许，再读写数据库。即使页面只显示自己的收藏，服务端仍要独立判断权限。

## 第一步，按路径画出一条记录

```text
readers / alice / saved / 17
集合      文档    子集合  文档
```

文档是一组有名字的字段。集合用来放一批文档。按上面路径找到最后的 17，里面约定有 `{title: "Blue Sea", done: false}`。`false` 是布尔值，只有真和假两种选择，`"false"` 则是五个字母组成的字符串。两者打印出来相似，用程序判断会得到不同结果。

## 第二步，把规则读成两个问题

打开配套 `firestore.rules`，找到 `match /readers/{reader}/saved/{book}`。花括号接收路径中变化的那一段，本次 reader 取值 alice，book 取值 17。下面节选的是 Firestore 规则语言，不能直接扔到 JavaScript 控制台。

```text
function own() {
  return request.auth != null && request.auth.uid == reader;
}
allow get, list, delete: if own();
allow create, update: if own() && valid();
```

- **这是谁的书单？** `request.auth` 记载请求身份。`!= null` 检查是否有登录身份。`&&` 两边都得成立，左边不成立就停止。`uid` 是用户的标识，`== reader` 要它与路径对应。Bob 的 uid 是 bob，即使能拼出这条路径也无法获得许可。
- **写完后会变成什么？** 读取、列出和删除要求是本人。创建和更新还要通过 `valid()`。其中 `request.resource.data` 指本次成功后将得到的完整文档。`keys().hasOnly(...)` 不允许列表外的字段，后续检查还要求标题是长度 1 到 60 的字符串，done 是布尔值。

当只修改 `done` 时，完整文档里仍有 title，因此可以继续检查标题。若只写 hasOnly，缺字段的对象也可能满足「没有多余字段」这个条件，要另外检查必需值。

## 第三步，分别用三种身份试

使用配套 06-serverless 中的 `firebase.json`、`firestore.rules` 和 `rules.test.mjs`。准备 Node.js 22 或 24、Java 21 和 Firebase CLI。只对隔离的本地模拟项目操作，不需要真实用户。第一个终端运行以下命令并保持开启。

```bash
npm install
firebase emulators:start --project demo-reader-lab --only firestore
```

另一个终端进入同一目录运行 `npm test`。看见 `owner write/update/read/delete OK` 等字样时，对照脚本中的下列三行。它们依赖前面创建的模拟环境和文档引用。

```js
await assertSucceeds(updateDoc(alice, {done:true}));
await assertFails(updateDoc(alice, {done:"true"}));
await assertFails(getDoc(bob));
```

`alice` 和 `bob` 这里是带不同模拟身份、指向同一文档的引用。`updateDoc` 请求局部更新，`getDoc` 请求读取。操作要等待数据库答复，所以用 `await`。外层 `assertSucceeds` 预期成功，`assertFails` 预期因权限拒绝。第二行被拒绝正是测试通过的条件。最后重新用 Alice 读取并检查，确认先前合法的布尔值仍是 true。

测试若连不上，先核对模拟器是否就绪、测试指定的 127.0.0.1 和 8428 是否一致。连接失败不算规则正确。服务端管理 SDK 的权限模型不同，不能用它代替这里的客户端规则测试。

<details>
<summary>自己预测再测　标题长度 60、61 和空字符串各会怎样？</summary>

在脚本中创建收藏之后、删除之前插入三行。`repeat(60)` 让字符 A 重复 60 次。合法写入会改变标题，所以要在原脚本对 Blue Sea 的内容检查之后插入。

```js
await assertSucceeds(updateDoc(alice, {title:"A".repeat(60)}));
await assertFails(updateDoc(alice, {title:"A".repeat(61)}));
await assertFails(updateDoc(alice, {title:""}));
```

只有第一个应成功。这三种边界已在本地模拟器检验。再加一个检查，确认最后读到的仍是 60 个 A。测试结束后回到第一个窗口按 Ctrl+C 停止模拟器。

</details>

[保护字段](https://firebase.google.com/docs/firestore/security/rules-fields)　·　[本地规则测试](https://firebase.google.com/docs/firestore/security/test-rules-emulator)　·　[Firebase CLI](https://firebase.google.com/docs/cli)

## 换个情况，自己判断

本人已登录，路径也属于本人，保存书单时将 done 写成 "false" 仍被 Firestore 练习规则拒绝。先改什么？

- **A**　把英文改成大写字符串 "FALSE"
- **B**　只要已经登录，任何字段类型都应该能通过
- **C**　把 done 改成布尔值 false

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 C。** 身份条件通过后还要验证写入结果。带双引号的是字符串，和规则要求的布尔类型不同。

**如果你选了 A**　只改变字母大小写，外面的引号仍让这个值保持字符串类型。

**如果你选了 B**　权限和数据有效性是独立要求。登录身份正确也要提交符合约定的内容。

</details>

---

**继续动手**　[给书目做一个无服务器查询入口和受权限保护的个人书单](../practice/06-serverless/README.md)　·　[独立完成一道变式](../practice/06-serverless/README.md#try-c0603)

**原始资料**　[firebase.google.com · 1](https://firebase.google.com/docs/build)　·　[firebase.google.com · 2](https://firebase.google.com/docs/firestore/security/get-started)

[← FaaS](faas.md)　·　[专题目录](README.md)　·　[CDN →](cdn.md)
