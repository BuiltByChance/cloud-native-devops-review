# Pod 已经 Running，为什么还不能接请求

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/03-kubernetes/README.md)　·　[独立练习](../practice/03-kubernetes/README.md#try-c0305)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[打开终端、进入目录、读命令、停止服务](basics/terminal.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[Bash 引号、变量、管道和参数](basics/bash.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

**需要时回看**　[控制循环](control-loop.md)　·　[Docker](docker.md)

你在容器课里运行过一个书目程序。启动后进程能回答「我活着」，却还没准备好回答「可以把读者送过来了吗」。Kubernetes 可以分别向程序问这两个问题。先认识它实际管理的运行单位，再读这两种探测。

## Pod 里装什么

Pod 是 Kubernetes 创建和调度的基本工作负载单位。一个 Pod 可以有一个容器，也可以有几个紧密协作的容器。它们一起分配到一个节点，通常共享网络空间，能通过 localhost 交流。需要共享文件时还要为它们配置共同使用的卷。

本实验一个 Pod 只有一个书目容器。想有两份相互替换的服务，就让控制器安排两个 Pod。把同一个监听 8080 的程序简单塞两份进同一个 Pod，反而可能争用同一端口，也不能把它们调度到两台不同机器。

## 先在纸上跑过前 16 秒

书目程序读取 `READY_DELAY=15s`，表示启动后的 15 秒内还在预热。用配套镜像中的服务规则推演。

| 启动后时间 | /live | /ready | 预期含义 |
| --- | --- | --- | --- |
| 进程尚未开始监听 | 可能无法建立连接 | 同样可能失败 | 等待应用启动 |
| 第 2 秒 | 200 alive | 503 warming | 进程能响应，仍在预热 |
| 第 14 秒 | 200 alive | 503 warming | 不应将新请求分配给它 |
| 第 16 秒 | 200 alive | 200 ready | 下一次探测成功后可变为就绪 |
| 若错误探测 /missing | /live 仍可成功 | 404 | 等时间解决不了路径错误 |

这里的程序自己没有禁止预热期间直接访问 /books。就绪探测告诉 Kubernetes 是否应把这个 Pod 用作常规流量的后端。绕开这套路由直连 Pod 时仍需考虑应用自身的行为。

## 逐行读探测配置

在配套 03-kubernetes 的 shelf.yaml 中找到 containers 下对应容器的以下部分。为了阅读这里省去了上层缩进，实际提交用完整清单。

```yaml
ports:
  - name: http
    containerPort: 8080
readinessProbe:
  httpGet:
    path: /ready
    port: http
  periodSeconds: 2
  timeoutSeconds: 3
  failureThreshold: 2
```

第一段给数值端口 8080 取名 http。短横线表示端口列表中的一项。因此后面的 `port: http` 引用了这个名字。`httpGet` 告诉所在节点的 kubelet 通过 HTTP GET 检查指定端口和路径。一般来说，HTTP 探测状态码在 200 至 399 范围为成功。这里返回 503 或 404 都算失败。

`periodSeconds` 设置探测周期，`timeoutSeconds` 限制一次等待时长。`failureThreshold` 指需要连续多少次失败才达到失败阈值。容器尚未通过首次就绪探测时，本来就还没准备好。实际探测时间受启动时刻、超时与调度影响，未就绪时就绪探测也可能更频繁，不要把周期乘阈值当成精确秒表。

## 三种探测影响不同动作

- readinessProbe 询问可不可以接正常流量。失败影响 Ready 条件与后端资格，只因这一项失败通常不会重启容器。
- livenessProbe 询问应用是否处于需要重启恢复的状态。本实验检查 /live。达到连续失败阈值后 kubelet 会按相应策略处理容器。若把暂时依赖故障也判成进程死亡，反复重启可能加重问题。
- startupProbe 适合启动特别慢的程序。配置它后，启动探测成功以前不会执行普通存活与就绪检查。本清单没有这项，所以预热会直接表现在就绪状态上。

`kubectl get pods` 输出中的 STATUS 显示 Running，表示 Pod 已进入相应运行阶段。READY 列的 `0/1` 表示一个常规容器中当前零个就绪。`RESTARTS` 仍可能为 0。要判断能否服务，还要检查标签选择、就绪条件、Service 后端地址和真实的业务请求。

<details>
<summary>诊断题　Running、0/1、重启 0 次已持续一分钟。已知正常预热 15 秒，先看什么？</summary>

先看该 Pod 的事件。若连续是 HTTP 404，对照清单中的路径、命名端口与代码登记的路由。若为 503，核实预热条件、依赖状态和实际延迟配置。若是连接失败，检查进程监听地址和端口。不要把 readinessProbe 关掉只为让状态变绿。

</details>

[Pod 的协作方式](https://kubernetes.io/docs/concepts/workloads/pods/)　·　[就绪、存活和启动探测](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)

## 换个情况，自己判断

Pod 显示 Running，但书目程序预热时就绪探测一直失败。通常希望 Service 怎样处理？

- **A**　一次就绪探测失败就必定立刻重启容器
- **B**　暂时不把普通业务流量交给它，待就绪后再纳入
- **C**　Running 已经保证每次查书都能成功

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 运行阶段只说明容器等处于相应生命周期。就绪判断帮助决定服务是否应该接收业务请求。

**如果你选了 A**　就绪探测主要影响接收流量。重启判断还涉及存活探测、启动探测和重启策略。

**如果你选了 C**　容器中的进程已经启动，依赖与数据却可能还没准备好。

</details>

---

**继续动手**　[Kubernetes 把两个副本接入 Service，再让一次发布卡在就绪探测](../practice/03-kubernetes/README.md)　·　[独立完成一道变式](../practice/03-kubernetes/README.md#try-c0305)

**原始资料**　[Kubernetes 文档 · 1](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)　·　[Kubernetes 文档 · 2](https://kubernetes.io/docs/concepts/workloads/pods/)

[← 控制循环](control-loop.md)　·　[专题目录](README.md)　·　[Kubernetes →](kubernetes.md)
