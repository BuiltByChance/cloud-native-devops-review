# 02　进程、内核与镜像

[← 上一章](01-ingress.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-02)　·　[下一章 →](03-orchestration.md)

> 同一份应用启动两个副本，哪些会共享，哪些必须隔离？

<a id="term-01"></a>

## 云原生（Cloud Native）

**第一次学**　[云原生，从「书目服务能不能换一份重新跑」开始](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/cloud-native.md)

**边做边看**　[16.02　把书目服务装进镜像，再从容器里读出资源限制](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/02-docker/README.md#learn-c0201)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/02-docker/README.md#try-c0201)

围绕可扩展、可管理和可观测的系统组织应用与运维。借助松耦合组件、声明式接口与自动化，让变化可以被频繁验证和恢复。

**例子**　书目服务按声明扩容，发布失败时依据错误率回退。重建任一实例后可从外部存储恢复所需状态。

**辨析**　单纯把一台手工维护的服务器搬进云端，依然可能缺少可重复交付、故障恢复和可观测性。

**合上笔记想一想**　如何用一次替换实例的演练检查系统的可恢复性？

原始资料　[cncf/toc](https://github.com/cncf/toc/blob/main/DEFINITION.md)

<a id="term-02"></a>

## 虚拟机（Virtual Machine / VM）

**第一次学**　[虚拟机开机时，究竟是哪一个系统在启动](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/virtual-machine.md)

**边做边看**　[16.01　让一台最小虚拟机自己报告内核、内存和第一个进程](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/01-vm/README.md#learn-c0202)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/01-vm/README.md#try-c0202)

软件模拟出 CPU、内存、磁盘和网卡等硬件环境，来宾系统在其中运行自己的内核和用户程序。

**例子**　同一宿主可以运行需要不同内核的两个来宾系统。重启其中一个来宾时，另一台通常可以继续工作。

**辨析**　独立内核增加启动和维护成本，物理宿主故障仍可能同时影响多个来宾。

**合上笔记想一想**　两套应用依赖互不兼容的内核版本，为什么可考虑分别放入虚拟机？

原始资料　[redhat.com](https://www.redhat.com/en/topics/virtualization/what-is-a-virtual-machine)

<a id="term-03"></a>

## Hypervisor（虚拟机监控程序）

**第一次学**　[Hypervisor 让来宾看见一台计算机，物理资源由谁安排](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/hypervisor.md)

**边做边看**　[16.01　让一台最小虚拟机自己报告内核、内存和第一个进程](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/01-vm/README.md#learn-c0203)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/01-vm/README.md#try-c0203)

在物理资源和虚拟机之间提供虚拟硬件与隔离，协调 CPU 调度、内存映射和设备访问。可直接运行在硬件上，也可依托宿主系统。

**例子**　两台 VM 各配置 4 个虚拟 CPU。宿主繁忙时它们可竞争物理执行时间，虚拟 CPU 数量不代表独占核心数。

**辨析**　对虚拟资源的超额分配要结合实际负载。只看单台来宾的配置难以判断整机是否饱和。

**合上笔记想一想**　为什么给两台虚拟机各分 4 个 vCPU 不等于拥有 8 个独占物理核心？

原始资料　[redhat.com](https://www.redhat.com/en/topics/virtualization/what-is-a-hypervisor)

<a id="term-04"></a>

## 容器（Container）

**第一次学**　[容器启动时运行了什么，为什么这个容器一秒就退出](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/container.md)

**边做边看**　[16.02　把书目服务装进镜像，再从容器里读出资源限制](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/02-docker/README.md#learn-c0204)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/02-docker/README.md#try-c0204)

普通 Linux 容器以受隔离和资源约束的进程运行应用，共享宿主内核，拥有独立的文件系统视图和可配置的网络等环境。

**例子**　同一镜像启动 A、B 两个容器。A 在自身可写层创建的文件，B 默认看不到。若挂载同一数据卷则可共享。

**辨析**　停止后再启动同一容器通常保留可写层，删除并重建则不能依赖它。持久数据应放入卷或外部服务。

**合上笔记想一想**　停止、重启和删除后重建，哪一步最可能丢失仅在可写层里的数据？

原始资料　[Docker 文档 · 1](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/) · [Docker 文档 · 2](https://docs.docker.com/engine/storage/)

<a id="term-05"></a>

## Docker

**第一次学**　[Docker 从构建镜像到分清「运行中」「已就绪」「已退出」](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/docker.md)

**边做边看**　[16.02　把书目服务装进镜像，再从容器里读出资源限制](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/02-docker/README.md#learn-c0205)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/02-docker/README.md#try-c0205)

围绕镜像构建、分发和容器运行提供工具。客户端向守护进程发出操作请求，镜像仓库保存并分发可复用的制品。

**例子**　先从 Dockerfile 构建镜像，推到仓库，再在测试机拉取同一摘要启动。环境差异通过配置和挂载传入。

**辨析**　构建完成不会自动更新已启动的容器。部署时要检查目标实例实际运行的镜像标识。

**合上笔记想一想**　刚推送了新镜像，旧容器为什么仍然输出旧版本号？

原始资料　[Docker 文档 · 1](https://docs.docker.com/engine/) · [Docker 文档 · 2](https://docs.docker.com/reference/cli/docker/image/build/)

<a id="term-06"></a>

## 镜像（Image）

**第一次学**　[镜像里到底有什么，逐行读完五行 Dockerfile](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/image.md)

**边做边看**　[16.02　把书目服务装进镜像，再从容器里读出资源限制](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/02-docker/README.md#learn-c0206)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/02-docker/README.md#try-c0206)

容器启动所用的只读文件系统层和运行配置。镜像层可以复用，运行实例另有自身状态，镜像可通过标签或内容摘要引用。

**例子**　今天和明天拉取同一 `stable` 标签可能得到不同制品。按相同摘要拉取，能明确指向特定镜像内容。

**辨析**　可变标签不适合作为回滚的唯一依据。镜像本身也不包含外接数据卷、运行中的内存或外部数据库。

**合上笔记想一想**　回滚记录里为什么要保留镜像摘要以及相应配置版本？

原始资料　[Docker 文档 · 1](https://docs.docker.com/build/concepts/dockerfile/) · [Docker 文档 · 2](https://docs.docker.com/reference/cli/docker/image/pull/#pull-an-image-by-digest-immutable-identifier)

<a id="term-07"></a>

## Namespaces（Linux 命名空间）

**第一次学**　[Linux 命名空间，为什么两个容器都可以显示 PID 1](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/namespaces.md)

**边做边看**　[16.02　把书目服务装进镜像，再从容器里读出资源限制](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/02-docker/README.md#learn-c0207)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/02-docker/README.md#try-c0207)

将特定全局资源的可见视图分隔开。PID、网络和挂载命名空间分别影响可见进程、网络栈和挂载点等。

**例子**　两个使用独立网络命名空间的容器都能在内部监听 8080。对外映射到同一宿主地址时，需要不同宿主端口或统一入口代理。

**辨析**　命名空间侧重能看到哪些资源，无法单独限制应用占用多少 CPU 或内存。

**合上笔记想一想**　两个容器内部都能用 8080，为什么不能直接占用同一宿主地址的同一端口？

原始资料　[man7.org](https://man7.org/linux/man-pages/man7/namespaces.7.html) · [Docker 文档](https://docs.docker.com/engine/network/port-publishing/)

<a id="term-08"></a>

## cgroups（Control Groups）

**第一次学**　[cgroups 怎样从两个数字读出 CPU 和内存上限](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/cgroups.md)

**边做边看**　[16.02　把书目服务装进镜像，再从容器里读出资源限制](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/02-docker/README.md#learn-c0208)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/02-docker/README.md#try-c0208)

Linux 内核按层级组织进程，并通过控制器统计、分配和限制 CPU、内存等资源。子组受到祖先组约束。

**例子**　在 cgroup v2 下，`cpu.max` 可限制周期内的 CPU 时间预算，`memory.max` 设置内存硬上限。持续内存压力可能触发组内 OOM。

**辨析**　CPU 权重影响竞争时的比例，配额约束总预算。资源限制与进程能看见哪些文件或接口属于不同问题。

**合上笔记想一想**　限制单个任务用量与隔离它的进程视图分别依靠什么？

原始资料　[docs.kernel.org](https://docs.kernel.org/admin-guide/cgroup-v2.html)

<a id="term-09"></a>

## PouchContainer

**第一次学**　[PouchContainer 从一条 ps 命令看懂旧项目里的客户端和后台服务](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/learn/pouchcontainer.md)

**边做边看**　[16.04　PouchContainer 从一条 ps 命令读懂客户端与守护进程](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/04-pouch/README.md#learn-c0209)　·　[独立练习与参考解法](https://github.com/BuiltByChance/cloud-native-devops-review/blob/main/practice/04-pouch/README.md#try-c0209)

阿里开源的容器引擎项目，提供容器与镜像管理能力，项目材料讨论富容器、运行时和与编排系统的集成。

**例子**　读旧系统架构图时，将 Pouch 放在节点侧，区分上层调度决策、容器引擎对生命周期的管理和底层实际执行。

**辨析**　适合用来理解历史工程取舍。选用旧引擎前需要核实维护状态、内核兼容、运行时接口与社区支持。

**合上笔记想一想**　看到 Pouch 和 Kubernetes 同时出现在一张图里，怎样区分两者的工作？

原始资料　[AliyunContainerService/pouch](https://github.com/AliyunContainerService/pouch)

## 串联练习

回到本章开头的问题，先画出或口述你的处理步骤。

<details>
<summary>对照一个具体场景</summary>

画两层结构。第一幅图是一台物理机上两台带各自内核的 VM，第二幅图是一台 Linux VM 里运行两个普通容器。分别圈出内核、进程视图、资源上限、只读镜像层和可写层。预测移除其一时，哪份本地数据会丢失。

</details>

[← 上一章](01-ingress.md)　·　[目录](../README.md)　·　[本章自测](../quiz.md#test-02)　·　[下一章 →](03-orchestration.md)
