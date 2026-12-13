# 容器编排，已经拿到能运行的镜像，还要解决哪几件事

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/03-kubernetes/README.md)　·　[独立练习](../practice/03-kubernetes/README.md#try-c0301)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[打开终端、进入目录、读命令、停止服务](basics/terminal.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[Bash 引号、变量、管道和参数](basics/bash.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

**需要时回看**　[Docker](docker.md)　·　[云原生](cloud-native.md)

你有一份书目镜像。现在要求始终有两个可提供查询的实例，发布新版本期间也要有人接请求。你手动运行了两次 docker run。十分钟后其中一台机器故障，原来的两次操作已经执行完了，谁来发现少了一个并补上？

容器编排系统接收你希望应用维持的状态，协调在哪里运行、要几份、如何接入网络、什么时候允许替换。先试着自己当一次调度员，理解每个决定依赖什么信息。

## 把两个副本放到两台机器

假设每个实例要求预留 300 单位 CPU、256 MiB 内存。节点就是提供运行资源的机器。这里用 1000 个 CPU 单位表示一个 CPU 的量。

| 节点 | 可分配 CPU | 可分配内存 | 足够再放一个吗 |
| --- | ---: | ---: | --- |
| a | 600 | 300 MiB | 可以，内存只够一个 |
| b | 400 | 700 MiB | 可以，CPU 只够一个 |
| c | 200 | 900 MiB | CPU 不够 |

把一份放 a，另一份放 b。若 a 故障，b 剩下 100 单位 CPU，c 只有 200，哪一台都不够单独放下新实例。即使合计恰好 300，也不能把这一份需要一起运行的实例随便拆成两半。编排系统能发现少了一份，也可能只能把新任务保持在等待调度的状态。维护目标不等于创造硬件。

## 用五个问题判断一次发布

1. **放在哪里**。用调度器按请求资源、节点约束等条件选择位置。
2. **怎么启动**。目标节点取得正确镜像，按配置启动程序，提供环境变量和必要存储。
3. **是否能接流量**。有进程还要等预热完成。探测返回的结果会影响路由。
4. **请求发给谁**。使用稳定的服务入口，底下具体实例和地址允许变化。
5. **失败后怎么办**。判断要重启一个容器、替换整份实例、等资源或恢复上一个版本。能自动重试与能自动纠正应用错误是两回事。

## 先练一次「总数正确，服务仍然不够」

保存 `capacity.py`，运行 `python capacity.py`。字典里每个名字对应一份实例，值表示当前状态。

```python
instances = {"old-a":"ready", "old-b":"ready", "new-c":"warming"}
for phase in ["warming", "ready", "failed"]:
    instances["new-c"] = phase
    ready = [k for k, v in instances.items() if v == "ready"]
    print(phase, len(instances), len(ready), ready)
```

`items()` 给出名字与状态，列表推导式只保留状态是 ready 的名字。三次总数都是 3，可接请求的分别为 2、3、2。一个状态叫 failed 的对象仍可存在于记录表中，不能简单把对象总数当健康实例数。这只是筛选模型，真实系统还会主动采取调度、替换等动作。

<details>
<summary>决策题　必须始终有两份可用，第三份还在 warming。能否先关掉一个旧的？</summary>

若没有其他可用后端，关掉后只剩一份，违反目标。可以等新实例就绪，或先准备额外资源。若新实例长期没有就绪，要检查探测路径、配置和依赖。下一步会用声明式配置把这些目标交给 Kubernetes。

</details>

[Kubernetes 与容器编排](https://kubernetes.io/docs/concepts/overview/)　·　[资源请求和限制](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)

## 换个情况，自己判断

人工启动两个实例后，一台主机退出。希望即使没有人再次下命令，也能在有资源时补回第二个实例。最需要什么？

- **A**　把初次启动的命令抄写两遍并放进笔记
- **B**　给两个实例使用相同的显示标题
- **C**　用编排系统持续维护副本数

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 C。** 目标长期保留后，系统才能在现实发生变化时再次比较并采取动作，还需要可用容量与启动条件。

**如果你选了 A**　笔记有助于复盘，无法自行观察后来的机器故障并启动替代者。

**如果你选了 B**　显示标题没有持续维护运行数量的行为。

</details>

---

**继续动手**　[Kubernetes 把两个副本接入 Service，再让一次发布卡在就绪探测](../practice/03-kubernetes/README.md)　·　[独立完成一道变式](../practice/03-kubernetes/README.md#try-c0301)

**原始资料**　[Kubernetes 文档](https://kubernetes.io/docs/concepts/overview/)

[← PouchContainer](pouchcontainer.md)　·　[专题目录](README.md)　·　[声明式管理 →](declarative.md)
