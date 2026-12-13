# 03　Kubernetes 把两个副本接入 Service，再让一次发布卡在就绪探测

[← 上一章](../02-docker/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-03)　·　[下一章 →](../04-pouch/README.md)

**验收目标**　能从 Deployment、Pod 和 EndpointSlice 定位一次发布故障，验证旧版本仍可服务，完成回滚和副本补齐。

**实测**　隔离虚拟机中的 K3s v1.37.3 单节点、containerd。实际加载上一章镜像，访问 Service，注入 404，核对 EndpointSlice，回滚并验证 Pod 重建。kind 启动命令供本地复现

<details>
<summary>本章文件 · 1 份</summary>

- [shelf.yaml](shelf.yaml)

</details>

## 先把对象关系串起来

<a id="learn-c0301"></a><a id="learn-c0302"></a><a id="learn-c0303"></a>

**先读懂这一步**　[容器编排](../../learn/orchestration.md)　·　[Kubernetes](../../learn/kubernetes.md)　·　[声明式管理](../../learn/declarative.md)

<details>
<summary>先修回顾与原始资料 · 容器编排 / Kubernetes / 声明式管理</summary>

**容器编排（Container Orchestration）**　跨主机协调容器工作负载的部署、调度、扩缩、网络与恢复。编排系统根据可用资源和约束安排运行位置，并跟踪运行状态。

[Kubernetes 文档](https://kubernetes.io/docs/concepts/overview/)　·　[独立练习](#try-c0301)

**Kubernetes（K8s）**　通过 API 对象管理集群。控制平面保存目标并协调调度，节点上的 kubelet 配合容器运行时维护分配给本节点的 Pod。

[Kubernetes 文档 · 1](https://kubernetes.io/docs/concepts/architecture/)　·　[Kubernetes 文档 · 2](https://kubernetes.io/docs/concepts/services-networking/service/)　·　[独立练习](#try-c0302)

**声明式管理（Declarative）**　在配置里描述希望保持的目标状态，系统比较实际状态并选择必要动作。配置版本可参与评审、差异分析和回退。

[Kubernetes 文档](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/declarative-config/)　·　[独立练习](#try-c0303)

</details>

把服务启动两次只是一个瞬间的动作。容器编排要求持续满足的目标是两份匹配的、能接流量的实例。Deployment 管理修订和 ReplicaSet，ReplicaSet 控制匹配的 Pod 数量。调度器选择合适节点，节点的 kubelet 让容器运行并执行探测。Service 用选择器找后端，EndpointSlice 记录地址与就绪条件。

准备**全新的本机实验集群**。第 02 章的镜像名为 `book-shelf:1`，跨平台时确保镜像与节点架构匹配。实测将 `docker save -o shelf.tar book-shelf:1` 的产物和所需系统镜像导入离线 K3s 节点，未访问托管集群。使用本地 Docker、kind 和 kubectl 时，以下是等效的准备方法。若已有同名集群，换个未占用的名字并同步更新 context。避免接入已有业务集群。

```sh
kind create cluster --name shelf-study
kind load docker-image book-shelf:1 --name shelf-study
kubectl --context kind-shelf-study get nodes
kubectl --context kind-shelf-study create namespace shelf-lab
bookctl() { kubectl --context kind-shelf-study --namespace shelf-lab "$@"; }
```

在同一 Bash 终端继续，本章用 bookctl 限定实验集群和命名空间。若用专用 K3s，则改为明确使用它的练习 kubeconfig，并只对该命名空间操作。清单中 `imagePullPolicy: Never` 要求每个候选节点都已有镜像。

**[shelf.yaml](shelf.yaml)**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: shelf
spec:
  replicas: 2
  selector:
    matchLabels:
      app: shelf
  template:
    metadata:
      labels:
        app: shelf
    spec:
      automountServiceAccountToken: false
      terminationGracePeriodSeconds: 5
      containers:
        - name: shelf
          image: book-shelf:1
          imagePullPolicy: Never
          ports:
            - name: http
              containerPort: 8080
          env:
            - name: READY_DELAY
              value: 15s
          readinessProbe:
            httpGet:
              path: /ready
              port: http
            periodSeconds: 2
            timeoutSeconds: 3
            failureThreshold: 2
          livenessProbe:
            httpGet:
              path: /live
              port: http
            periodSeconds: 10
            timeoutSeconds: 3
            failureThreshold: 3
          resources:
            requests:
              cpu: 10m
              memory: 12Mi
            limits:
              cpu: 500m
              memory: 64Mi
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            runAsNonRoot: true
            capabilities:
              drop: ["ALL"]
            seccompProfile:
              type: RuntimeDefault
---
apiVersion: v1
kind: Service
metadata:
  name: shelf
spec:
  selector:
    app: shelf
  ports:
    - name: http
      port: 80
      targetPort: http
```

## 第一次 apply，观察目标逐步实现

<a id="learn-c0304"></a><a id="learn-c0305"></a>

**先读懂这一步**　[控制循环](../../learn/control-loop.md)　·　[Pod 与就绪探测](../../learn/pod-readiness.md)

<details>
<summary>先修回顾与原始资料 · 控制循环 / Pod 与就绪探测</summary>

**控制循环（Control Loop）**　控制器持续观察当前状态，对照期望值执行调谐，再观察动作产生的结果。多个控制器协作，逐步消除差距。

[Kubernetes 文档 · 1](https://kubernetes.io/docs/concepts/architecture/controller/)　·　[Kubernetes 文档 · 2](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)　·　[独立练习](#try-c0304)

**Pod 与就绪探测（Readiness Probe）**　同一 Pod 内的容器共享网络和可选卷。就绪探测向平台报告应用能否接收流量，存活探测用于判断是否需要重启容器。

[Kubernetes 文档 · 1](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)　·　[Kubernetes 文档 · 2](https://kubernetes.io/docs/concepts/workloads/pods/)　·　[独立练习](#try-c0305)

</details>

```sh
bookctl apply -f shelf.yaml
bookctl get deploy,rs,pods,svc -o wide
bookctl rollout status deployment/shelf --timeout=180s
bookctl get endpointslices -l kubernetes.io/service-name=shelf \
  -o=jsonpath='{.items[*].endpoints[*].conditions.ready}'
```

1. `spec.replicas` 是期望值，`status.readyReplicas` 是已满足条件的数量。控制器反复比较并协调。apply 返回只说明请求被处理，后面的 rollout status 才等待工作负载就绪。
2. Pod 是调度单元。同一 Pod 的容器共享网络空间。此处只有一个容器，监听 8080，命名为 http。Deployment 的 selector 必须匹配模板标签，Service 的 selector 决定要找哪些 Pod。Service 端口是 80，targetPort 使用容器端口名 http。
3. 容器启动初期 `/live` 能返回成功，`/ready` 约 15 秒内返回 503。Ready 失败会影响它作为普通流量后端的资格。存活探测持续失败则会按策略重启容器。启动较慢时还可以配置 startupProbe。
4. 本次就绪后应为 2/2，EndpointSlice 显示两个 true。实测从集群内访问 Service 的 ClusterIP 加 `/books` 得到图书 17。ClusterIP 一般只在集群内部可路由。

本机查看业务响应可另用 `bookctl port-forward service/shelf 18080:80` 保持在前台，再在另一终端执行 `curl http://127.0.0.1:18080/books`。端口转发会选取后端 Pod，能证明业务响应，不能独自证明集群内负载均衡。检查后 Ctrl+C 关闭转发。

## 故意让新版本探测 404

仅在上述临时集群执行。用战略合并补丁改动同名容器的 readinessProbe 路径，保留 /live。等新 Pod 运行超过预热时间后查看。

```sh
bookctl patch deployment shelf --type=strategic -p '{"spec":{"template":{"spec":{"containers":[{"name":"shelf","readinessProbe":{"httpGet":{"path":"/missing"}}}]}}}}'
bookctl get pods -o wide
bookctl get events --field-selector reason=Unhealthy
bookctl get endpointslices -l kubernetes.io/service-name=shelf \
  -o=jsonpath='{.items[*].endpoints[*].conditions.ready}'
bookctl rollout history deployment/shelf
```

| 观察项 | 本次实际现象 | 可得出的结论 |
| --- | --- | --- |
| 两个旧 Pod | Running，1/1 | 仍然可用 |
| 新 Pod | Running，0/1，重启 0 次 | 进程在运行，尚未就绪 |
| 事件 | 预热期见过 503，错误路径持续 404 | 把临时预热和永久路由错误分开 |
| EndpointSlice | 两个 true，一个 false，顺序可变 | 新地址已记录，不能作为普通就绪后端 |
| Service | 仍返回图书 17 | 旧后端能继续接流量 |

为什么会临时有三个 Pod？默认滚动更新策略允许在目标数量之上创建额外实例。两副本时，25% 的 maxSurge 向上取整为 1，25% 的 maxUnavailable 向下取整为 0。新 Pod 没通过就绪探测，旧副本无法按预期逐步退出。空等不能改正错误的路径。

## 回滚后再拿走一个副本

```sh
bookctl rollout undo deployment/shelf
bookctl rollout status deployment/shelf --timeout=180s
bookctl get pods -l app=shelf
```

先确认错误修订的 Pod 已退出，且本章已有两个正常副本。下面取其中一个**临时练习 Pod** 模拟实例消失。在没有持久业务数据的本地环境执行。记录前后名称和 UID。

```sh
victim="$(bookctl get pods -l app=shelf -o=jsonpath='{.items[0].metadata.name}')"
bookctl delete pod "$victim" --wait=false
bookctl get pods -l app=shelf -w
```

看到两个 1/1 后 Ctrl+C 停止观察。`bookctl get deployment shelf` 应恢复 2/2。实测一份旧 Pod 保留，另一份换了名称和 IP。这种自愈依赖仍然存在的所有者对象和可用资源。若删除 Deployment，期望本身已经消失，结果会不同。源清单仍应修正为正确的探测路径，避免下次重新发布问题版本。

**改写题**　把清单副本数改为 3 后重新 apply，核对就绪地址数。再临时让 Service 的标签值与 Pod 不一致，预判 Deployment 是否仍能变为 3/3，并观察地址集合。恢复后检查。若出现 ErrImageNeverPull，先核对引擎与集群的镜像存储以及节点架构。结束后可以用 `bookctl delete -f shelf.yaml` 清理这两项练习对象。仅当确认 kind 集群为本章新建且无其他工作负载时，才用 `kind delete cluster --name shelf-study` 释放它。

[kind 加载镜像](https://kind.sigs.k8s.io/docs/user/quick-start/) · [K3s 离线运行](https://docs.k3s.io/installation/airgap) · [Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) · [探测](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) · [EndpointSlice](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-c0301"></a>

### 容器编排（Container Orchestration）

只用容器命令启动两份实例，和交给 Deployment 维护两份副本相比，移走其中一个后谁负责恢复？

<details>
<summary>核对做法与结果</summary>

对照期望副本数与现有副本数。Deployment 管理 ReplicaSet，后者补齐 Pod，调度器选择节点，节点端启动容器。服务发现通过标签和就绪状态决定可供流量使用的端点。

[回看讲解](#learn-c0301)

</details>

<a id="try-c0302"></a>

### Kubernetes（K8s）

将练习 Deployment 的副本改成 3，核对 Deployment、Pod、Service 与 EndpointSlice 的一致性。

<details>
<summary>核对做法与结果</summary>

先确认操作的是临时集群和专用命名空间。在同一清单修改 replicas，apply 后等待就绪，再看匹配标签与 ready 端点。若卡在拉镜像，检查本例的 Never 策略和节点本地镜像。

[回看讲解](#learn-c0302)

</details>

<a id="try-c0303"></a>

### 声明式管理（Declarative）

只在文件中把期望副本从 2 改成 3，不提交给 API。再 apply 相同清单两次。

<details>
<summary>核对做法与结果</summary>

仅编辑文件不会更新集群。提交后 spec 反映新期望，status 逐步追上。重复提交相同声明不应多加三份。检查是否有其他控制器也在写同一个字段。

[回看讲解](#learn-c0303)

</details>

<a id="try-c0304"></a>

### 控制循环（Control Loop）

在专用练习环境让一个受管理的 Pod 消失。用哪几份证据说明恢复过程？

<details>
<summary>核对做法与结果</summary>

事前记录 UID、期望与就绪数。事件发生后观察 ReplicaSet 和新的 Pod UID，等待替代实例通过就绪探测。应用副本补齐并不证明旧实例本地文件自动恢复。

[回看讲解](#learn-c0304)

</details>

<a id="try-c0305"></a>

### Pod 与就绪探测（Readiness Probe）

把新版本的 readiness 路径改为不存在的地址，保持 liveness 正常。为什么能看到 Running 但 0/1？

<details>
<summary>核对做法与结果</summary>

检查探测 404、Ready 条件与 EndpointSlice 的 ready 标记。存活与接流量是两种判断。核对旧副本仍服务，再回滚，确认全部目标副本就绪且 /books 返回预期。

[回看讲解](#learn-c0305)

</details>

---

[← 上一章](../02-docker/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-03)　·　[下一章 →](../04-pouch/README.md)
