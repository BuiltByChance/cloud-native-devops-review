# 容器、编排与云平台 · 技术与任务对照

[回到专题首页](../README.md)　·　[闭卷自测](quiz.md)

按技术名搜索，点左栏进入对应操作。右栏直达规范、官方手册、维护方文档或原始论文。

[改错挑战 · 界面显示 2 个可用副本，为什么不能宣布发布完成](challenge/README.md)

## [01　让一台最小虚拟机自己报告内核、内存和第一个进程](01-vm/README.md)

| 技术或概念 | 动手验证 | 资料 |
| --- | --- | --- |
| [虚拟机（Virtual Machine / VM）](01-vm/README.md#learn-c0202) | [做题](01-vm/README.md#try-c0202) | [redhat.com](https://www.redhat.com/en/topics/virtualization/what-is-a-virtual-machine) |
| [Hypervisor（虚拟机监控程序）](01-vm/README.md#learn-c0203) | [做题](01-vm/README.md#try-c0203) | [redhat.com](https://www.redhat.com/en/topics/virtualization/what-is-a-hypervisor) |

## [02　把书目服务装进镜像，再从容器里读出资源限制](02-docker/README.md)

| 技术或概念 | 动手验证 | 资料 |
| --- | --- | --- |
| [云原生（Cloud Native）](02-docker/README.md#learn-c0201) | [做题](02-docker/README.md#try-c0201) | [cncf/toc](https://github.com/cncf/toc/blob/main/DEFINITION.md) |
| [容器（Container）](02-docker/README.md#learn-c0204) | [做题](02-docker/README.md#try-c0204) | [Docker 文档 · 1](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/)　·　[Docker 文档 · 2](https://docs.docker.com/engine/storage/) |
| [Docker](02-docker/README.md#learn-c0205) | [做题](02-docker/README.md#try-c0205) | [Docker 文档 · 1](https://docs.docker.com/engine/)　·　[Docker 文档 · 2](https://docs.docker.com/reference/cli/docker/image/build/) |
| [镜像（Image）](02-docker/README.md#learn-c0206) | [做题](02-docker/README.md#try-c0206) | [Docker 文档 · 1](https://docs.docker.com/build/concepts/dockerfile/)　·　[Docker 文档 · 2](https://docs.docker.com/reference/cli/docker/image/pull/#pull-an-image-by-digest-immutable-identifier) |
| [Namespaces（Linux 命名空间）](02-docker/README.md#learn-c0207) | [做题](02-docker/README.md#try-c0207) | [man7.org](https://man7.org/linux/man-pages/man7/namespaces.7.html)　·　[Docker 文档](https://docs.docker.com/engine/network/port-publishing/) |
| [cgroups（Control Groups）](02-docker/README.md#learn-c0208) | [做题](02-docker/README.md#try-c0208) | [docs.kernel.org](https://docs.kernel.org/admin-guide/cgroup-v2.html) |

## [03　Kubernetes 把两个副本接入 Service，再让一次发布卡在就绪探测](03-kubernetes/README.md)

| 技术或概念 | 动手验证 | 资料 |
| --- | --- | --- |
| [容器编排（Container Orchestration）](03-kubernetes/README.md#learn-c0301) | [做题](03-kubernetes/README.md#try-c0301) | [Kubernetes 文档](https://kubernetes.io/docs/concepts/overview/) |
| [Kubernetes（K8s）](03-kubernetes/README.md#learn-c0302) | [做题](03-kubernetes/README.md#try-c0302) | [Kubernetes 文档 · 1](https://kubernetes.io/docs/concepts/architecture/)　·　[Kubernetes 文档 · 2](https://kubernetes.io/docs/concepts/services-networking/service/) |
| [声明式管理（Declarative）](03-kubernetes/README.md#learn-c0303) | [做题](03-kubernetes/README.md#try-c0303) | [Kubernetes 文档](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/declarative-config/) |
| [控制循环（Control Loop）](03-kubernetes/README.md#learn-c0304) | [做题](03-kubernetes/README.md#try-c0304) | [Kubernetes 文档 · 1](https://kubernetes.io/docs/concepts/architecture/controller/)　·　[Kubernetes 文档 · 2](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) |
| [Pod 与就绪探测（Readiness Probe）](03-kubernetes/README.md#learn-c0305) | [做题](03-kubernetes/README.md#try-c0305) | [Kubernetes 文档 · 1](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)　·　[Kubernetes 文档 · 2](https://kubernetes.io/docs/concepts/workloads/pods/) |

## [04　PouchContainer 从一条 ps 命令读懂客户端与守护进程](04-pouch/README.md)

| 技术或概念 | 动手验证 | 资料 |
| --- | --- | --- |
| [PouchContainer](04-pouch/README.md#learn-c0209) | [做题](04-pouch/README.md#try-c0209) | [AliyunContainerService/pouch](https://github.com/AliyunContainerService/pouch) |

## [05　Terraform 计划一次变更，Ansible 把它写成应用配置](05-iac/README.md)

| 技术或概念 | 动手验证 | 资料 |
| --- | --- | --- |
| [基础设施即代码（IaC）](05-iac/README.md#learn-c0501) | [做题](05-iac/README.md#try-c0501) | [developer.hashicorp.com](https://developer.hashicorp.com/terraform/intro) |
| [Terraform](05-iac/README.md#learn-c0502) | [做题](05-iac/README.md#try-c0502) | [developer.hashicorp.com · 1](https://developer.hashicorp.com/terraform/intro)　·　[developer.hashicorp.com · 2](https://developer.hashicorp.com/terraform/language/state) |
| [Ansible](05-iac/README.md#learn-c0503) | [做题](05-iac/README.md#try-c0503) | [docs.ansible.com · 1](https://docs.ansible.com/ansible/latest/getting_started/introduction.html)　·　[docs.ansible.com · 2](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html) |

## [06　给书目做一个无服务器查询入口和受权限保护的个人书单](06-serverless/README.md)

| 技术或概念 | 动手验证 | 资料 |
| --- | --- | --- |
| [Serverless（无服务器）](06-serverless/README.md#learn-c0601) | [做题](06-serverless/README.md#try-c0601) | [AWS](https://aws.amazon.com/what-is/serverless-computing/) |
| [FaaS（Function as a Service）](06-serverless/README.md#learn-c0602) | [做题](06-serverless/README.md#try-c0602) | [AWS 文档 · 1](https://docs.aws.amazon.com/lambda/latest/dg/welcome.html)　·　[AWS 文档 · 2](https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html) |
| [BaaS（Backend as a Service）](06-serverless/README.md#learn-c0603) | [做题](06-serverless/README.md#try-c0603) | [firebase.google.com · 1](https://firebase.google.com/docs/build)　·　[firebase.google.com · 2](https://firebase.google.com/docs/firestore/security/get-started) |

## [07　在边缘缓存不同语言的书目，隔离会员请求](07-edge/README.md)

| 技术或概念 | 动手验证 | 资料 |
| --- | --- | --- |
| [边缘计算（Edge Computing）](07-edge/README.md#learn-c0604) | [做题](07-edge/README.md#try-c0604) | [AWS](https://aws.amazon.com/what-is/edge-computing/)　·　[developers.cloudflare.com](https://developers.cloudflare.com/workers/reference/how-workers-works/) |
| [CDN（Content Delivery Network）](07-edge/README.md#learn-c0605) | [做题](07-edge/README.md#try-c0605) | [AWS 文档 · 1](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Introduction.html)　·　[AWS 文档 · 2](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/understanding-the-cache-key.html) |
