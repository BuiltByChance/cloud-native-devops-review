# 控制循环，目标只交一次，实例为什么消失后还会补回来

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/03-kubernetes/README.md)　·　[独立练习](../practice/03-kubernetes/README.md#try-c0304)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Bash 引号、变量、管道和参数](basics/bash.md)

**需要时回看**　[声明式管理](declarative.md)

上一课的 plan 函数只告诉你当下要做什么。即使第一次顺利达到两份，之后一个进程退出，现实又改变了。控制器需要持续获取新的状态，比较它和目标，必要时执行动作，再观察动作是否生效。这个反复进行的过程叫控制循环。

## 用几行代码把时间也放进来

保存为 `reconcile.py`，运行 `python reconcile.py`。本模型只处理数量，刻意让每轮最多补一份。

```python
wanted = 2
running = 0
for turn in range(1, 6):
    if turn == 4:
        running -= 1
    before = running
    if running < wanted:
        running += 1
    elif running > wanted:
        running -= 1
    print(turn, before, running)
```

`range(1, 6)` 产生 1 到 5。第 4 轮开头人为减少 1，模拟一份实例消失。`before` 保存这一轮采取动作之前看到的数量，`+= 1` 加一，`-= 1` 减一。elif 是前一个条件不成立时再试另一个条件。

| 第几轮 | 看见几份 | 动作后 | 原因 |
| ---: | ---: | ---: | --- |
| 1 | 0 | 1 | 补一份 |
| 2 | 1 | 2 | 再补一份 |
| 3 | 2 | 2 | 一致，保持 |
| 4 | 1 | 2 | 模拟故障后重新补齐 |
| 5 | 2 | 2 | 保持 |

第四轮并没有重新提交目标，程序也能采取动作，因为 wanted 仍然存在。再将 wanted 改成 3，记录第几轮第一次到达三份。

## 真正的控制器不能把加一当成创建成功

创建请求已经交给系统，容器可能还在等待镜像、等待节点、启动或预热。观察到的现状也可能稍有延迟。若每次观察都只数就绪数，看到没有就不断创建，可能造出大量还在启动的实例。不同控制器需要分别理解已经创建、仍在进行、达到条件与失败这些状态。

在 Kubernetes 里，Deployment 控制器管理发布所需的 ReplicaSet。ReplicaSet 负责维持对应的 Pod 数量。调度器为尚未放置的 Pod 选择节点。节点上的 kubelet 让容器按清单运行并报告状态。各自关注不同对象，通过 API 中记录的状态衔接。实际实现可以监听变化再处理，无需每个控制器一直不停地扫描所有对象。

## 让一个错误永远无法靠重试解决

把 `running += 1` 那一行换成 `print("missing image")`，同时删掉模拟第四轮消失的两行。程序每轮仍然想创建，但实际永远是零。若配置了一个节点上不存在的镜像，而且禁止自动拉取，重复下发同样的目标也解决不了问题。应检查事件和配置，准备镜像或修正引用。

<details>
<summary>思考题　移除一份 Pod 与移除管理这些副本的 Deployment，系统应该做出相同反应吗？</summary>

已有管理对象继续要求两份时，受管 Pod 消失通常会促使控制器补齐。移除管理对象时，这份目标也不再存在，后续还受所有者关系和删除策略影响。如果另有系统不断从版本库恢复这份声明，需要把更上层的目标一并考虑。无需在真实业务集群试删除。

</details>

[Kubernetes 控制器](https://kubernetes.io/docs/concepts/architecture/controller/)　·　[ReplicaSet](https://kubernetes.io/docs/concepts/workloads/controllers/replicaset/)

## 换个情况，自己判断

控制器发出创建两份实例的请求，但其中一份实际启动失败。下一轮判断缺口时，应依据什么？

- **A**　重新读取状态，核对进行中和已完成的动作
- **B**　直接认定上次计划全部成功，不再读取实际状态
- **C**　无论上次结果怎样，每次循环都重新增加两份

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 A。** 发出命令与结果生效有时间差，也可能失败。再次观察能防止漏补或重复创建。

**如果你选了 B**　计划描述上次想做的事，无法证明实例已经运行。

**如果你选了 C**　无条件追加会让成功的部分反复增加，逐渐偏离总量目标。

</details>

---

**继续动手**　[Kubernetes 把两个副本接入 Service，再让一次发布卡在就绪探测](../practice/03-kubernetes/README.md)　·　[独立完成一道变式](../practice/03-kubernetes/README.md#try-c0304)

**原始资料**　[Kubernetes 文档 · 1](https://kubernetes.io/docs/concepts/architecture/controller/)　·　[Kubernetes 文档 · 2](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

[← 声明式管理](declarative.md)　·　[专题目录](README.md)　·　[Pod 与就绪探测 →](pod-readiness.md)
