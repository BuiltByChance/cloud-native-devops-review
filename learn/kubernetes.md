# Kubernetes 从两个书目副本出发，修复一次卡住的滚动发布

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/03-kubernetes/README.md)　·　[独立练习](../practice/03-kubernetes/README.md#try-c0302)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[打开终端、进入目录、读命令、停止服务](basics/terminal.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[Bash 引号、变量、管道和参数](basics/bash.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

**需要时回看**　[容器编排](orchestration.md)　·　[声明式管理](declarative.md)　·　[控制循环](control-loop.md)　·　[Pod 与就绪探测](pod-readiness.md)　·　[Docker](docker.md)

手头已有 `book-shelf:1` 镜像。目标有三项。让两份书目程序同时提供服务，给它们一个固定名字，发布出错时还能恢复旧版本。下面先把一份真实清单翻译成日常语言，再运行、检查、制造一个只发生在练习集群里的 404，最后恢复。

## 谁接收你的命令，谁真的运行程序

Kubernetes 也写作 K8s，负责管理容器化应用的部署与运行。集群包含负责管理的控制平面和运行工作负载的节点。单机实验可以把这些角色放在一台机器上。

| 名称 | 负责什么 | 这一课怎样看见它 |
| --- | --- | --- |
| kubectl | 命令行客户端，向 API 提交或查询对象 | apply、get、describe |
| API Server | 接收、验证与提供集群对象的访问 | 从清单建立 Deployment 和 Service |
| Deployment | 管理 Pod 模板、版本和发布过程 | shelf 的期望副本数与修订 |
| ReplicaSet | 维持一批符合条件的 Pod | 同一个版本有几份实例 |
| 调度器 | 为需要运行的 Pod 选节点 | get pods -o wide 的 NODE 列 |
| kubelet | 让本节点按规格运行容器并探测 | Ready、重启次数、事件 |
| Service 和 EndpointSlice | 提供稳定的访问入口，记录后端地址等信息 | shelf 的端口、可用地址和条件 |

## 第一步，先查清入口和环境

若暂时没有能运行容器的环境，可以直接读第二步和第四步的实测表。要操作请先在自己的独立本机实验环境完成 Docker 那篇的构建步骤，准备 kind、kubectl 和本机 Docker 引擎。kind 可以用本地容器创建临时 Kubernetes 集群。节点环境需能取得所需的基础镜像。配套实测使用独立 K3s 单节点与 containerd，下面的 kind 命令是方便复现的另一种本机入口。

确认没有同名集群后，从 03-kubernetes 目录在同一个 Bash 窗口执行。整个实验只操作全新创建的练习资源，不要去掉上下文限制。

```bash
kind create cluster --name shelf-study
kind load docker-image book-shelf:1 --name shelf-study
kubectl --context kind-shelf-study get nodes
kubectl --context kind-shelf-study create namespace shelf-lab
bookctl() { kubectl --context kind-shelf-study --namespace shelf-lab "$@"; }
```

第一行建集群，第二行把镜像送进节点。宿主 Docker 里有镜像，并不保证节点的容器运行时也能看到它。第三行应出现你的实验节点并进入 Ready。`--context` 指定本次 kubectl 使用的集群、用户等连接设置。namespace 是 Kubernetes 中区分一组资源名称的范围，和 Linux 的进程命名空间用途不同。

最后一行定义 Bash 函数。`"$@"` 保留你后面传给 bookctl 的所有参数。以后 `bookctl get pods` 实际就是带有明确 context 和 namespace 的 kubectl 命令。换窗口时函数不会自动出现，需要只重建这行定义。

## 第二步，用三条线把两份 YAML 对象连起来

打开 shelf.yaml，从顶部看到 `kind: Deployment`。读到单独一行 `---` 后是 `kind: Service`，两个对象在同一文件里。沿着下面三条线用编辑器逐个找到对应字段。

1. **谁被管理**。`spec.replicas: 2` 表示需要两份。Deployment 选择条件中的 `app: shelf` 匹配 Pod 模板上的同名标签。模板像一份创建新 Pod 时照着填的说明，包括 image、端口和环境变量。`imagePullPolicy: Never` 只使用节点已有镜像。
2. **谁接请求**。Service 的 selector 要找 `app: shelf`。Service 对外提供的集群内端口为 80。`targetPort: http` 根据名字找到 Pod 的 `containerPort: 8080`。因此「请求进 80」和「程序听 8080」可以同时成立。
3. **什么时候接请求**。`READY_DELAY` 的值为 15s。探测路径 /ready 在预热后才成功。`resources.requests` 参与调度，`limits` 限制使用。500m 的 CPU 表示半个 CPU 的量，64Mi 指 64 MiB 内存。

## 第三步，交给集群再检查状态

```bash
bookctl apply -f shelf.yaml
bookctl get deploy,rs,pods,svc -o wide
bookctl rollout status deployment/shelf --timeout=180s
bookctl get endpointslices -l kubernetes.io/service-name=shelf -o yaml
```

`-f` 后面是文件。apply 成功表示声明已交给系统。deploy、rs、pods、svc 是这次要列的资源类型，`-o wide` 要求更多列。`rollout status` 等这次发布完成，限定最多 180 秒。最后一行用 `-l` 按标签筛选，输出后端信息，找 endpoints 下的 addresses 和 conditions.ready。预热后应看到两个就绪后端。

想从宿主试读，运行 `bookctl port-forward service/shelf 18080:80` 并保持窗口打开。另一个窗口浏览 `http://127.0.0.1:18080/books`，应看到书号 17。结束转发按 Ctrl+C。端口转发选一个后端访问，只能核验这条路径，未证明多副本负载均衡。

## 第四步，读一次故障现场

仅在上述本机练习集群按配套「故意让新版本探测 404」执行补丁，将就绪路径换成 `/missing`，保留存活路径 `/live`。修改的是 Pod 模板，系统会建一个新修订。超过预热时间仍不成功时，依次检查以下命令。

```bash
bookctl get pods -o wide
bookctl get events --field-selector reason=Unhealthy
bookctl get endpointslices -l kubernetes.io/service-name=shelf -o yaml
bookctl rollout history deployment/shelf
```

实际隔离单节点实验的结果如下。Pod 名字、IP 和地址顺序可能变化。

| 看到的事实 | 怎样解释 |
| --- | --- |
| 两个旧 Pod 仍是 1/1 | 旧版本还在服务 |
| 一个新 Pod 为 Running、0/1、零重启 | 程序活着，但就绪检查没有通过 |
| 事件不断出现 HTTP 404 | 探测的路径不存在，继续等待也不会改变 |
| 就绪条件出现两个 true、一个 false | 三个地址中只有两个符合普通流量的就绪要求 |

目标只有两个，怎么会短暂看到三个？默认滚动更新允许多建一定比例的实例，也限制同时有多少份不可用。两副本时默认允许额外的 25% 向上取整为 1，允许不可用的 25% 向下取整为 0。新的一份一直没就绪，旧的两份就不能按预期继续退出。

## 第五步，恢复并复查

```bash
bookctl rollout undo deployment/shelf
bookctl rollout status deployment/shelf --timeout=180s
bookctl get deploy,pods
```

undo 将应用的 Pod 模板恢复到先前可用的修订。等到恢复 2/2，再检查后端和书目响应。若源文件也含错误，应修正它，否则下次 apply 可能再现故障。若报 `ErrImageNeverPull`，检查镜像是否真正进入对应节点，架构、名字和标签是否都匹配。

完成后按配套说明清理自己建立的练习对象和临时集群。先核对集群名及其中资源。不要对共享环境执行教学中的删除和故障操作。

<details>
<summary>独立题　把 Service 的 selector 改成 app 为 shelf-typo，Pod 模板不动。Deployment 还能是 2/2 吗？</summary>

可以。应用的两个 Pod 仍然可以通过自己的就绪探测，但 Service 的新选择条件找不到它们。先比较 `bookctl get pods --show-labels` 与 `bookctl get service shelf -o yaml` 中的 selector，再查 EndpointSlice。恢复到 app 为 shelf 后重新 apply，复查两个就绪地址。这个故障和上面的探测 404 表现不同。

</details>

[架构](https://kubernetes.io/docs/concepts/architecture/)　·　[Deployment 滚动更新](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)　·　[Service](https://kubernetes.io/docs/concepts/services-networking/service/)　·　[kind 导入本地镜像](https://kind.sigs.k8s.io/docs/user/quick-start/)

## 换个情况，自己判断

Kubernetes 滚动更新时，新 Pod 一直未就绪，旧副本还在服务。怎样判断是否可以宣布发布成功？

- **A**　核实 rollout 状态和新副本就绪情况，实测服务响应
- **B**　能打开一次首页就说明所有新副本都已替换完成
- **C**　提交清单的命令一返回，就等于上线流程全部完成

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 A。** 旧副本可能仍在回答请求。需要证明目标版本已经就绪且业务行为正确，必要时处理失败的发布。

**如果你选了 B**　单次访问可能由旧副本处理。它无法证明新版本的数量和状态。

**如果你选了 C**　提交成功表示系统接受了期望状态，后面的调度和容器启动仍需要时间。

</details>

---

**继续动手**　[Kubernetes 把两个副本接入 Service，再让一次发布卡在就绪探测](../practice/03-kubernetes/README.md)　·　[独立完成一道变式](../practice/03-kubernetes/README.md#try-c0302)

**原始资料**　[Kubernetes 文档 · 1](https://kubernetes.io/docs/concepts/architecture/)　·　[Kubernetes 文档 · 2](https://kubernetes.io/docs/concepts/services-networking/service/)

[← Pod 与就绪探测](pod-readiness.md)　·　[专题目录](README.md)　·　[基础设施即代码 →](iac.md)
