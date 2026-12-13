# 容器、编排与云平台实战笔记

先弄清一个程序怎样启动、要哪些文件和资源，再追踪怎样复制它、分配工作以及在退出后恢复服务。

**第一次学**　[从保存文件、运行命令开始](learn/basics/README.md)　·　[看懂术语和符号](learn/basics/symbols.md)　·　[逐步看](learn/walk.md)　·　[第 1 篇　虚拟机开机时，究竟是哪一个系统在启动](learn/virtual-machine.md)　·　[全部 22 篇讲解](learn/README.md)

**短路线**　[让一个镜像启动成可访问的服务](learn/README.md)　先核对程序是否会一直运行，再分别指出容器里的端口和浏览器使用的端口。

以一个可以预热、探测和替换的书目服务为主线。先启动自己的 Linux 来宾，再构建一份最小镜像，用同一镜像验证 Kubernetes 的副本与流量。最后让配置可以复现，练习函数、个人书单权限和边缘缓存。

- 想先做出可用服务，按 02 → 03 实操。需要独立的本地容器环境和本地练习集群。01 用软件仿真理解内核边界，04 面向维护旧 Pouch 项目的读者。
- 05 到 07 各自可运行，分别使用 Terraform 与 Ansible、Python 与 Firebase 模拟器、Node 与 Miniflare。无需开通付费云账号。
- 假数据与临时练习环境用于观察行为。书中的单节点参数、缺少远程认证的本机示范和极小资源分配都不能直接用于真实部署。

[下载源码与笔记 ZIP](https://github.com/BuiltByChance/cloud-native-devops-review/archive/refs/heads/main.zip)　·　[首次运行指南](https://github.com/BuiltByChance/web-protocols-review/blob/main/GETTING_STARTED.md)　·　[按词查找](practice/index.md)　·　[闭卷自测](practice/quiz.md)　·　[离线阅读](https://github.com/BuiltByChance/cloud-native-devops-review/raw/refs/heads/main/workshop.html)　·　[18 个专题总目录](https://github.com/BuiltByChance/web-protocols-review/blob/main/WORKSHOPS.md)

**7 章 · 22 个条目 · 22 道分项练习与对应解法 · 1 道改错挑战 · 1 项综合验收**

## 按技术从头看

先看讲解中的例子，做篇末情境题，对照三种说法的理由。再合上答案自己改一个条件，到配套实作对照源码。

**01　让一台最小虚拟机自己报告内核、内存和第一个进程**

[虚拟机](learn/virtual-machine.md)　·　[Hypervisor](learn/hypervisor.md)

**02　把书目服务装进镜像，再从容器里读出资源限制**

[云原生](learn/cloud-native.md)　·　[容器](learn/container.md)　·　[镜像](learn/image.md)　·　[Docker](learn/docker.md)　·　[Namespaces](learn/namespaces.md)　·　[cgroups](learn/cgroups.md)

**03　Kubernetes 把两个副本接入 Service，再让一次发布卡在就绪探测**

[容器编排](learn/orchestration.md)　·　[声明式管理](learn/declarative.md)　·　[控制循环](learn/control-loop.md)　·　[Pod 与就绪探测](learn/pod-readiness.md)　·　[Kubernetes](learn/kubernetes.md)

**04　PouchContainer 从一条 ps 命令读懂客户端与守护进程**

[PouchContainer](learn/pouchcontainer.md)

**05　Terraform 计划一次变更，Ansible 把它写成应用配置**

[基础设施即代码](learn/iac.md)　·　[Terraform](learn/terraform.md)　·　[Ansible](learn/ansible.md)

**06　给书目做一个无服务器查询入口和受权限保护的个人书单**

[Serverless](learn/serverless.md)　·　[FaaS](learn/faas.md)　·　[BaaS](learn/baas.md)

**07　在边缘缓存不同语言的书目，隔离会员请求**

[CDN](learn/cdn.md)　·　[边缘计算](learn/edge-computing.md)

## 第一次动手

从仓库下载 ZIP 并解压。准备 Python 3，进入 [practice/06-serverless](practice/06-serverless/README.md)。

`python -m unittest -v test_handler.py`

**通过条件**　本机处理器区分成功、参数错误、资源不存在和方法错误。此步无需云账户。

## 改错挑战

**[界面显示 2 个可用副本，为什么不能宣布发布完成](practice/challenge/README.md)**　读懂 Deployment 状态快照，用观察代次、修订进度和可用数量共同判断是否放行。

在 `practice/challenge` 中先运行检查，观察失败再改代码。初始版本故意保留问题。Python 3.13。已验证初始实现触发失败，参考实现通过同一套 6 项检查。

## 构建镜像、验证副本、声明基础设施并处理边缘请求

各章以对应的章节文件夹为工作目录。先预测结果，再运行示例。完成章末的改写任务后，用下方综合练习检验自己能否脱离原代码。

| 章节 | 完成时能验证什么 | 验证范围 |
| --- | --- | --- |
| [01　让一台最小虚拟机自己报告内核、内存和第一个进程](practice/01-vm/README.md) | 能构造一个最小 initramfs，指出虚拟机启动链上谁提供虚拟设备、谁执行内核、谁启动用户态进程。 | 实测 |
| [02　把书目服务装进镜像，再从容器里读出资源限制](practice/02-docker/README.md) | 能独立构建一个最小镜像，检查运行中容器的命名空间和资源配额，区分活着与可以接流量。 | 实测 |
| [03　Kubernetes 把两个副本接入 Service，再让一次发布卡在就绪探测](practice/03-kubernetes/README.md) | 能从 Deployment、Pod 和 EndpointSlice 定位一次发布故障，验证旧版本仍可服务，完成回滚和副本补齐。 | 实测 |
| [04　PouchContainer 从一条 ps 命令读懂客户端与守护进程](practice/04-pouch/README.md) | 能在隔离环境构建客户端，解释 ps 与 ps -a 的请求差异，读懂旧项目里的镜像、容器和运行时操作。 | 部分实测 |
| [05　Terraform 计划一次变更，Ansible 把它写成应用配置](practice/05-iac/README.md) | 能区分声明、计划、状态和实际文件，预演从 2 到 3 的变更，并证明第二次执行不再产生修改。 | 实测 |
| [06　给书目做一个无服务器查询入口和受权限保护的个人书单](practice/06-serverless/README.md) | 能实现 HTTP API 的 Lambda 事件处理器，给客户端直连的托管数据编写访问规则，并用三种身份做正反测试。 | 部分实测 |
| [07　在边缘缓存不同语言的书目，隔离会员请求](practice/07-edge/README.md) | 能设计缓存键和绕过条件，写出边缘请求处理程序，用响应与回源次数证明公共缓存没有混入会员结果。 | 部分实测 |

## 独立验收

做一次可回滚的书目发布。为镜像新增版本标识，设置启动后 15 秒内仍在预热。提供三份可核对的证据。

1. 记录镜像标识、容器 UID、内存上限和就绪请求结果。用同一镜像启动两个副本，比较目标、运行、就绪三种数量。
2. 给新版本配置错误探测路径。检查服务地址与事件，恢复正确版本并再次读取书目。提交一张发布前、故障中、恢复后的状态表。
3. 用代码管理非敏感配置，重复应用后应无变更。公共内容按语言缓存，个人收藏只有本人可读写。提供一条缓存错误和一条授权错误的回归测试，说明还有哪些条件必须在真实环境检验。

## 怎样核对

每章开头注明实际验证的环境和边界。章内可展开概念回顾和原始资料。示例使用练习数据，真实系统还需根据版本、权限、容量与部署环境核对。

**离线复习**　解压后打开 `workshop.html`，点「入门 → 动手改代码」试运行简单的网页。可以在代码旁查语法、选择情境题答案并查看理由、在本机记录进度。首次装依赖和查阅外部资料可能需要网络。

## 接着练

[17　服务监控、日志与前端观测](https://github.com/BuiltByChance/observability-practice)　·　[18　版本控制与持续交付](https://github.com/BuiltByChance/git-cicd-practice)

[跨专题总目录](https://github.com/BuiltByChance/web-protocols-review/blob/main/WORKSHOPS.md)　·　[双窗口综合项目](https://github.com/BuiltByChance/web-protocols-review/blob/main/practice/project/README.md)

## 补充速查 · 云原生、运维与工程协作

这里保留跨专题的 67 条知识速查。每个词条都能跳转到配套的完整练习。

[词条索引](index.md)　·　[概念自测](quiz.md)　·　[离线速查](https://github.com/BuiltByChance/cloud-native-devops-review/raw/refs/heads/main/review.html)　·　[小实验 · 控制循环与副本就绪](lab/README.md)
