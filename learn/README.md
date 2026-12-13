# 容器、编排与云平台 · 从头学

[专题首页](../README.md)　·　[从保存文件开始](basics/README.md)　·　[查语法](basics/symbols.md)　·　[逐步看](walk.md)　·　[按词找练习](../practice/index.md)　·　[闭卷自测](../practice/quiz.md)

先弄清一个程序怎样启动、要哪些文件和资源，再追踪怎样复制它、分配工作以及在退出后恢复服务。

## 先完成一件小事　让一个镜像启动成可访问的服务

[进程、日志、端口、磁盘与容器](basics/ops.md) → [Bash 引号、变量、管道和参数](basics/bash.md) → [Go 函数、返回值与条件](basics/go.md) → [容器](container.md) → [镜像](image.md) → [Docker](docker.md)

先核对程序是否会一直运行，再分别指出容器里的端口和浏览器使用的端口。

## 逐篇学习

第一次读代码，先按 [基础课目录](basics/README.md) 选择要补的写法。每篇开头给出本篇会用到的基础。遇到长程序先跟一组明确输入，看执行到哪一行时结果发生变化。每篇结尾有一道情境题，先选答案，再展开三种说法的理由，最后独立修改配套程序。

| 顺序 | 这篇解决什么问题 | 动手 |
| ---: | --- | --- |
| 01 | [虚拟机开机时，究竟是哪一个系统在启动](virtual-machine.md) | [实作 01](../practice/01-vm/README.md#learn-c0202) · [自己试](../practice/01-vm/README.md#try-c0202) |
| 02 | [Hypervisor 让来宾看见一台计算机，物理资源由谁安排](hypervisor.md) | [实作 01](../practice/01-vm/README.md#learn-c0203) · [自己试](../practice/01-vm/README.md#try-c0203) |
| 03 | [云原生，从「书目服务能不能换一份重新跑」开始](cloud-native.md) | [实作 02](../practice/02-docker/README.md#learn-c0201) · [自己试](../practice/02-docker/README.md#try-c0201) |
| 04 | [容器启动时运行了什么，为什么这个容器一秒就退出](container.md) | [实作 02](../practice/02-docker/README.md#learn-c0204) · [自己试](../practice/02-docker/README.md#try-c0204) |
| 05 | [镜像里到底有什么，逐行读完五行 Dockerfile](image.md) | [实作 02](../practice/02-docker/README.md#learn-c0206) · [自己试](../practice/02-docker/README.md#try-c0206) |
| 06 | [Docker 从构建镜像到分清「运行中」「已就绪」「已退出」](docker.md) | [实作 02](../practice/02-docker/README.md#learn-c0205) · [自己试](../practice/02-docker/README.md#try-c0205) |
| 07 | [Linux 命名空间，为什么两个容器都可以显示 PID 1](namespaces.md) | [实作 02](../practice/02-docker/README.md#learn-c0207) · [自己试](../practice/02-docker/README.md#try-c0207) |
| 08 | [cgroups 怎样从两个数字读出 CPU 和内存上限](cgroups.md) | [实作 02](../practice/02-docker/README.md#learn-c0208) · [自己试](../practice/02-docker/README.md#try-c0208) |
| 09 | [PouchContainer 从一条 ps 命令看懂旧项目里的客户端和后台服务](pouchcontainer.md) | [实作 04](../practice/04-pouch/README.md#learn-c0209) · [自己试](../practice/04-pouch/README.md#try-c0209) |
| 10 | [容器编排，已经拿到能运行的镜像，还要解决哪几件事](orchestration.md) | [实作 03](../practice/03-kubernetes/README.md#learn-c0301) · [自己试](../practice/03-kubernetes/README.md#try-c0301) |
| 11 | [声明式管理，把「再开两个」改写为「最后要有两个」](declarative.md) | [实作 03](../practice/03-kubernetes/README.md#learn-c0303) · [自己试](../practice/03-kubernetes/README.md#try-c0303) |
| 12 | [控制循环，目标只交一次，实例为什么消失后还会补回来](control-loop.md) | [实作 03](../practice/03-kubernetes/README.md#learn-c0304) · [自己试](../practice/03-kubernetes/README.md#try-c0304) |
| 13 | [Pod 已经 Running，为什么还不能接请求](pod-readiness.md) | [实作 03](../practice/03-kubernetes/README.md#learn-c0305) · [自己试](../practice/03-kubernetes/README.md#try-c0305) |
| 14 | [Kubernetes 从两个书目副本出发，修复一次卡住的滚动发布](kubernetes.md) | [实作 03](../practice/03-kubernetes/README.md#learn-c0302) · [自己试](../practice/03-kubernetes/README.md#try-c0302) |
| 15 | [基础设施即代码，从「请再开一份」改成可检查的变更](iac.md) | [实作 05](../practice/05-iac/README.md#learn-c0501) · [自己试](../practice/05-iac/README.md#try-c0501) |
| 16 | [Terraform 读懂一份 main.tf，先预览再应用](terraform.md) | [实作 05](../practice/05-iac/README.md#learn-c0502) · [自己试](../practice/05-iac/README.md#try-c0502) |
| 17 | [Ansible 把三个值写进文件，为什么第二次没有改动](ansible.md) | [实作 05](../practice/05-iac/README.md#learn-c0503) · [自己试](../practice/05-iac/README.md#try-c0503) |
| 18 | [Serverless 让谁等请求，谁负责记住收藏](serverless.md) | [实作 06](../practice/06-serverless/README.md#learn-c0601) · [自己试](../practice/06-serverless/README.md#try-c0601) |
| 19 | [FaaS 亲手把一次查书请求交给 Python 函数](faas.md) | [实作 06](../practice/06-serverless/README.md#learn-c0602) · [自己试](../practice/06-serverless/README.md#try-c0602) |
| 20 | [BaaS 让读者自己保存书单，谁来拒绝越权和错误数据](baas.md) | [实作 06](../practice/06-serverless/README.md#learn-c0603) · [自己试](../practice/06-serverless/README.md#try-c0603) |
| 21 | [CDN 为什么第二次访问快了，换个语言又慢了](cdn.md) | [实作 07](../practice/07-edge/README.md#learn-c0605) · [自己试](../practice/07-edge/README.md#try-c0605) |
| 22 | [边缘计算，在请求到达源站前写一段判断](edge-computing.md) | [实作 07](../practice/07-edge/README.md#learn-c0604) · [自己试](../practice/07-edge/README.md#try-c0604) |

---

[专题首页](../README.md)　·　[从保存文件开始](basics/README.md)　·　[查语法](basics/symbols.md)　·　[逐步看](walk.md)　·　[按词找练习](../practice/index.md)　·　[闭卷自测](../practice/quiz.md)
