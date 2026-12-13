# 03　让系统自动恢复目标副本数

[← 上一章](02-containers.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-03)　·　[下一章 →](04-delivery.md)

> 写下需要三个副本之后，谁发现少了一个，又是谁实际把它启动起来？

<a id="term-01"></a>

## 容器编排（Container Orchestration）

**第一次学**　[容器编排，已经拿到能运行的镜像，还要解决哪几件事](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/orchestration.md)

**边做边看**　[16.03　Kubernetes 把两个副本接入 Service，再让一次发布卡在就绪探测](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/03-kubernetes/README.md#learn-c0301)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/03-kubernetes/README.md#try-c0301)

跨主机协调容器工作负载的部署、调度、扩缩、网络与恢复。编排系统根据可用资源和约束安排运行位置，并跟踪运行状态。

**例子**　目录服务需要三个副本并尽量分散到不同节点。节点失效后，可由控制器补建副本并重新安排运行位置。

**辨析**　副本分散要显式考虑故障域和容量。三个副本全在同一宿主时，宿主故障仍可能使服务中断。

**合上笔记想一想**　已有三个容器，为何还需要关心它们落在哪些节点？

原始资料　[Kubernetes 文档](https://kubernetes.io/docs/concepts/overview/)

<a id="term-02"></a>

## Kubernetes（K8s）

**第一次学**　[Kubernetes 从两个书目副本出发，修复一次卡住的滚动发布](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/kubernetes.md)

**边做边看**　[16.03　Kubernetes 把两个副本接入 Service，再让一次发布卡在就绪探测](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/03-kubernetes/README.md#learn-c0302)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/03-kubernetes/README.md#try-c0302)

通过 API 对象管理集群。控制平面保存目标并协调调度，节点上的 kubelet 配合容器运行时维护分配给本节点的 Pod。

**例子**　Deployment 管理版本和副本集，Service 为符合选择条件的一组 Pod 提供稳定入口。替换 Pod 时客户端仍可使用这个服务名。

**辨析**　最小调度单元是 Pod，可含多个紧密协作的容器。保持固定 Pod IP 会让调用方依赖短暂实例。

**合上笔记想一想**　Pod 替换后地址可能改变，应用怎样靠 Service 名称继续调用？

原始资料　[Kubernetes 文档 · 1](https://kubernetes.io/docs/concepts/architecture/) · [Kubernetes 文档 · 2](https://kubernetes.io/docs/concepts/services-networking/service/)

<a id="term-03"></a>

## 声明式管理（Declarative）

**第一次学**　[声明式管理，把「再开两个」改写为「最后要有两个」](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/declarative.md)

**边做边看**　[16.03　Kubernetes 把两个副本接入 Service，再让一次发布卡在就绪探测](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/03-kubernetes/README.md#learn-c0303)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/03-kubernetes/README.md#try-c0303)

在配置里描述希望保持的目标状态，系统比较实际状态并选择必要动作。配置版本可参与评审、差异分析和回退。

**例子**　将 Deployment 的 `spec.replicas` 从 2 改为 3，重复提交目标仍是 3。若每次都命令“再启动一个”，重复运行会继续增加。

**辨析**　提交成功只说明 API 接受了目标。实际能否满足，还依赖配额、调度、镜像和健康条件。

**合上笔记想一想**　为什么重复提交相同的副本声明，通常不会一直扩容？

原始资料　[Kubernetes 文档](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/declarative-config/)

<a id="term-04"></a>

## 控制循环（Control Loop）

**第一次学**　[控制循环，目标只交一次，实例为什么消失后还会补回来](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/control-loop.md)

**边做边看**　[16.03　Kubernetes 把两个副本接入 Service，再让一次发布卡在就绪探测](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/03-kubernetes/README.md#learn-c0304)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/03-kubernetes/README.md#try-c0304)

控制器持续观察当前状态，对照期望值执行调谐，再观察动作产生的结果。多个控制器协作，逐步消除差距。

**例子**　期望 3 个副本，现有 2 个，ReplicaSet 控制器请求创建一个 Pod。调度器选择节点，节点启动容器，就绪探测决定是否接收常规流量。

**辨析**　故障、配额不足或镜像拉取失败会使实际状态长期偏离目标。应结合事件与状态条件判断原因。

**合上笔记想一想**　副本目标是 3，只有 2 个 Ready，为什么控制循环也可能在正常工作？

原始资料　[Kubernetes 文档 · 1](https://kubernetes.io/docs/concepts/architecture/controller/) · [Kubernetes 文档 · 2](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

<a id="term-05"></a>

## Pod 与就绪探测（Readiness Probe）

**第一次学**　[Pod 已经 Running，为什么还不能接请求](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/pod-readiness.md)

**边做边看**　[16.03　Kubernetes 把两个副本接入 Service，再让一次发布卡在就绪探测](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/03-kubernetes/README.md#learn-c0305)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/03-kubernetes/README.md#try-c0305)

同一 Pod 内的容器共享网络和可选卷。就绪探测向平台报告应用能否接收流量，存活探测用于判断是否需要重启容器。

**例子**　书目应用还在加载索引时进程已经运行，先让就绪探测失败，加载完成才接入常规 Service 流量。

**辨析**　把暂时的外部依赖波动直接当作进程死亡可能造成反复重启。启动慢时还可设置启动探测。

**合上笔记想一想**　为什么进程已经运行却仍然不该承接用户请求？

原始资料　[Kubernetes 文档 · 1](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [Kubernetes 文档 · 2](https://kubernetes.io/docs/concepts/workloads/pods/)

## 串联练习

回到本章开头的问题，先画出或口述你的处理步骤。

<details>
<summary>对照一个具体场景</summary>

把一个 Deployment 的期望副本设为 3。假设一个 Pod 被删除，追踪 ReplicaSet 补建、调度器选节点、kubelet 启动到就绪检查通过的步骤。若没有可用节点，新 Pod 会等待，期望值仍是 3。

</details>

[← 上一章](02-containers.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-03)　·　[下一章 →](04-delivery.md)
