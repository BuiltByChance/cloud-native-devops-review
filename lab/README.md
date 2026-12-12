# 实验 · 声明了 3 个副本，为什么只有 1 个就绪？

[回到复习目录](../README.md) · [查看模拟程序](demo.py)

在九轮模拟中跟踪同一组 Pod。你会看到三种情况都能让就绪数少于目标值，但处理方式不同。第一个 Pod 的就绪检查失败，第三个 Pod 一直等不到容量，第二个 Pod 则被外部删除。

## 先预测三个数字

一组副本的目标数量是 3，起初集群只能容纳 2 个等大的 Pod。每个 Pod 分配资源后至少还要等一轮才能通过检查。每轮按下面的顺序处理。

1. **控制器调整对象数。** 先看受管 Pod 有几个，少了就创建，多了就删除。
2. **调度器分配资源。** 只给仍在等待且有容量可用的 Pod 分配位置。
3. **模拟就绪检查。** 区分已经分配资源的 Pod 中，哪些可以接收请求，哪些仍未就绪。

运行前预测第 3 轮的三个数。已有 3 个 Pod，容量还是 2，之前已就绪的 p1 检查失败。此时有几个 Pod 等待调度，几个已分配但未就绪，几个就绪？

## 运行并核对

在仓库根目录使用 Python 3.8 或更高版本执行以下命令。程序只用标准库和内存，既不连接集群也不修改本地配置。

```bash
python -B lab/demo.py
```

若在系统中使用 `python3` 命令，将 `python` 换成 `python3` 即可。每轮的 `goal` 是目标副本数，`cap` 是总容量，`change` 只记录控制器本轮的增删动作。后三列把全部受管 Pod 分成互不重叠的三组，短横线表示空集或没有操作。

```text
tick goal cap  change       waiting  not-ready  ready
   1    3   2  +p1,+p2,+p3  p3       p1,p2      -
   2    3   2  -            p3       -          p1,p2
   3    3   2  -            p3       p1         p2
   4    3   3  -            -        p3         p1,p2
   5    3   3  -            -        -          p1,p2,p3
   6    3   3  +p4          -        p4         p1,p3
   7    3   3  -            -        -          p1,p3,p4
   8    2   3  -p4          -        -          p1,p3
   9    2   3  -            -        -          p1,p3
PASS
```

程序检查九轮中每个 Pod 所在的集合及控制器动作。所有结果与预期相符，才会输出 `PASS`。

## 逐轮复盘

<details>
<summary>第 1 至 3 轮，为什么没有继续创建 p4？</summary>

第 1 轮就已经有 3 个受管对象。p3 一直等不到剩余容量，前两个 Pod 到第 2 轮才就绪。第 3 轮 p1 的就绪检查失败，资源仍由它占用，所以等待、已分配未就绪、就绪各有 1 个。此时检查应用就绪条件与调度约束，比继续增加副本目标更有针对性。

</details>

<details>
<summary>第 4 至 5 轮，增加容量后为什么没有立即达到 3 个就绪？</summary>

第 4 轮 p1 恢复，p3 获得新容量。控制器无需再创建 Pod，但 p3 仍需等待启动和检查。第 5 轮三个 Pod 才全部就绪。容量足够与应用可以接收请求是两个独立判断。

</details>

<details>
<summary>第 6 至 7 轮，p2 消失后为什么出现了新编号？</summary>

第 6 轮开始时模拟外部删除 p2。控制器发现只剩两个受管对象，因此补建 p4。它有自己的身份和启动过程，第 7 轮才就绪。与第 3 轮对照，p1 当时仍存在，只有就绪状态发生了变化。

</details>

<details>
<summary>第 8 至 9 轮，如何识别系统已经稳定？</summary>

第 8 轮将目标改成 2，模型按固定规则移除 p4。第 9 轮目标、容量和外部输入没有变化，再次执行相同控制逻辑也没有任何增删。反复核对当前状态不会反复创建已存在的副本。

</details>

## 用两次改动检验理解

在练习副本中一次只改一处。预设检查仍对应原来的九轮，所以改动后程序应报告观察结果与预期不同。重点是先预测哪一行最早发生变化。

- 把第 4 轮的总容量从 3 改成 2，其他轮保持原样。p3 会多等一轮，第 5 轮刚获得位置时仍未就绪。
- 把第 6 轮的外部删除改成就绪失败，即将 `(3, 3, None, "p2")` 换为 `(3, 3, "p2", None)`。该轮都只有两个就绪副本，但新版本不会创建 p4。比较两次的 `change` 列。

## 模型与真实集群的差异

| 本实验的假设 | 真实集群中还要核对的条件 |
| --- | --- |
| 一个控制器直接维护一组相同的 Pod | 常见做法是 Deployment 管理 ReplicaSet，后者维护 Pod。滚动更新可能同时存在新旧 ReplicaSet |
| 三个阶段严格按轮次执行 | 控制器、调度器和节点上的 kubelet 异步工作。状态可延迟，轮次无法直接换算成秒数 |
| 每个 Pod 只占一个等大位置 | 调度需要逐节点检查 CPU、内存等资源请求和其他约束。集群总余量充足也可能无合适节点 |
| 三列是本实验自定义的互斥分组 | Kubernetes 的 `Pending` 也可能包含拉取镜像等过程。`Running` 描述阶段，`Ready` 则是独立状况 |
| 删除立即完成，缩容时固定先删最新对象 | 真实场景还涉及终止宽限期、删除顺序、更新策略及探针阈值，不宜根据示例推断具体被删对象 |

## 官方资料

- 读 [控制器](https://kubernetes.io/zh-cn/docs/concepts/architecture/controller/)、[ReplicaSet](https://kubernetes.io/zh-cn/docs/concepts/workloads/controllers/replicaset/) 和 [Deployment](https://kubernetes.io/zh-cn/docs/concepts/workloads/controllers/deployment/)，对应程序中的 `reconcile`。
- 对照 [Kubernetes 调度器](https://kubernetes.io/zh-cn/docs/concepts/scheduling-eviction/kube-scheduler/) 和 [容器资源管理](https://kubernetes.io/zh-cn/docs/concepts/configuration/manage-resources-containers/)，解释 p3 为什么需要等待。
- 用 [Pod 的生命周期](https://kubernetes.io/zh-cn/docs/concepts/workloads/pods/pod-lifecycle/) 核对 Pod 阶段、就绪状况与探针的作用。
