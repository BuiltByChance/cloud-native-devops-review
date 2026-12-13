# 06　代码在哪里运行，内容从哪里返回

[← 上一章](05-operations.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-06)　·　[下一章 →](07-git.md)

> 用户离机房很远，怎样区分静态文件加速、靠近用户计算和后端按需执行？

<a id="term-01"></a>

## Serverless（无服务器）

**第一次学**　[Serverless 让谁等请求，谁负责记住收藏](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/serverless.md)

**边做边看**　[16.06　给书目做一个无服务器查询入口和受权限保护的个人书单](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/06-serverless/README.md#learn-c0601)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/06-serverless/README.md#try-c0601)

平台承担底层服务器供应、容量调度与部分运行维护，开发者围绕托管服务或代码单元交付功能。具体计费与伸缩规则视产品而定。

**例子**　封面上传后触发处理，空闲期间无需手工维护一组专用工作机。团队仍负责超时、错误处理、数据权限和预算。

**辨析**　平台托管不会消除资源限制。响应时间受冷启动、网络、并发配额与下游容量影响。

**合上笔记想一想**　为什么把接口换成托管函数，仍然可能把数据库连接耗尽？

原始资料　[AWS](https://aws.amazon.com/what-is/serverless-computing/)

<a id="term-02"></a>

## FaaS（Function as a Service）

**第一次学**　[FaaS 亲手把一次查书请求交给 Python 函数](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/faas.md)

**边做边看**　[16.06　给书目做一个无服务器查询入口和受权限保护的个人书单](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/06-serverless/README.md#learn-c0602)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/06-serverless/README.md#try-c0602)

以函数作为部署执行单元，平台按事件调用用户代码，负责安排执行环境和伸缩。调用可能重试，运行环境也可能被回收或复用。

**例子**　对象新增事件触发缩略图生成。用源对象版本和尺寸组成输出标识，处理相同事件两次仍只得到同一份目标结果。

**辨析**　本地内存与临时目录可辅助优化，不能作为跨调用稳定的数据源。需要持久化的进度要放到外部。

**合上笔记想一想**　同一封面事件到达两次，怎样避免生成重复记录？

原始资料　[AWS 文档 · 1](https://docs.aws.amazon.com/lambda/latest/dg/welcome.html) · [AWS 文档 · 2](https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html)

<a id="term-03"></a>

## BaaS（Backend as a Service）

**第一次学**　[BaaS 让读者自己保存书单，谁来拒绝越权和错误数据](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/baas.md)

**边做边看**　[16.06　给书目做一个无服务器查询入口和受权限保护的个人书单](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/06-serverless/README.md#learn-c0603)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/06-serverless/README.md#try-c0603)

托管平台通过 SDK 或 API 直接提供认证、数据库、对象存储等后端能力。应用配置数据模型与访问规则，必要时再补充自定义服务。

**例子**　读书应用调用 Firebase Authentication 登录，用 Firestore 保存私人书单。安全规则依据认证身份限制每个人可读写的文档。

**辨析**　登录成功只能说明身份。即使客户端隐藏了他人的书单入口，数据库规则也必须独立限制数据访问。

**合上笔记想一想**　使用托管登录后，还需要在哪里限制书单的访问范围？

原始资料　[firebase.google.com · 1](https://firebase.google.com/docs/build) · [firebase.google.com · 2](https://firebase.google.com/docs/firestore/security/get-started)

<a id="term-04"></a>

## 边缘计算（Edge Computing）

**第一次学**　[边缘计算，在请求到达源站前写一段判断](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/edge-computing.md)

**边做边看**　[16.07　在边缘缓存不同语言的书目，隔离会员请求](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/07-edge/README.md#learn-c0604)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/07-edge/README.md#try-c0604)

在靠近用户或数据产生位置的节点执行部分计算，减少到中心区域的往返。适合短路径判断、响应改写或局部处理。

**例子**　边缘函数读取语言偏好，把访客导向对应的公共目录版本。若每个请求仍跨洲访问中心数据库，端到端延迟仍受远程读取制约。

**辨析**　运行时能力、执行时限、一致性要求与数据位置需要一起评估。逻辑移近用户并不保证所需数据也更近。

**合上笔记想一想**　边缘函数执行只需几毫秒，为何用户仍然可能等很久？

原始资料　[AWS](https://aws.amazon.com/what-is/edge-computing/) · [developers.cloudflare.com](https://developers.cloudflare.com/workers/reference/how-workers-works/)

<a id="term-05"></a>

## CDN（Content Delivery Network）

**第一次学**　[CDN 为什么第二次访问快了，换个语言又慢了](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/cdn.md)

**边做边看**　[16.07　在边缘缓存不同语言的书目，隔离会员请求](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/07-edge/README.md#learn-c0605)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/07-edge/README.md#try-c0605)

通过分布式边缘节点交付内容。满足缓存条件的请求命中可用副本后就近返回，未命中则按配置访问上级缓存或源站。

**例子**　封面采用带版本的文件名，公开内容可以长期缓存。替换封面时更新文件名，让页面引用新 URL，减少旧图残留。

**辨析**　缓存键应涵盖会改变表示的维度。个性化响应应隔离或禁止共享缓存，避免复用给其他用户。

**合上笔记想一想**　为什么同一书目的封面可以公用缓存，读者的借阅记录却不能照搬？

原始资料　[AWS 文档 · 1](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Introduction.html) · [AWS 文档 · 2](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/understanding-the-cache-key.html)

## 串联练习

回到本章开头的问题，先画出或口述你的处理步骤。

<details>
<summary>对照一个具体场景</summary>

把书目封面、语言选择、登录和缩略图处理分给 CDN、边缘逻辑、托管认证和事件函数。分别写出缓存键、失败时的默认语言、用户访问边界和重复事件的处理方式。最后说明为何书单不能像公共封面一样共享缓存。

</details>

[← 上一章](05-operations.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-06)　·　[下一章 →](07-git.md)
