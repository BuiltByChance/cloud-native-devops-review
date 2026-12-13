# Linux 命名空间，为什么两个容器都可以显示 PID 1

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/02-docker/README.md)　·　[独立练习](../practice/02-docker/README.md#try-c0207)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[Bash 引号、变量、管道和参数](basics/bash.md)　·　[Go 函数、返回值与条件](basics/go.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

**需要时回看**　[容器](container.md)　·　[Docker](docker.md)

刚才用 Docker 跑 `/shelf info`，屏幕上出现 `pid=1 host=book-one`。换个容器再跑，PID 也可能是 1。这并不意味着两次用了同一个进程。解释这个数字之前，要问从谁的视角查看。

Linux 命名空间为一类系统资源提供独立视图。PID 命名空间决定进程编号和可见范围，UTS 涉及主机名，网络命名空间涉及接口和端口，挂载命名空间涉及能看到的挂载关系。它们可分别设置，知道两进程在一个网络视图中并不能推断它们一定共享所有其他视图。

## 从两次打印建立直觉

按 Docker 那篇生成镜像，在自己全新的 Linux Docker 实验环境运行，确认 shelf-a 与 shelf-b 名字未使用。这里不用发布端口。

```bash
docker run -d --rm --name shelf-a --hostname one --network=none book-shelf:1
docker run -d --rm --name shelf-b --hostname two --network=none book-shelf:1
docker exec shelf-a /shelf info
docker exec shelf-a /shelf info
docker exec shelf-b /shelf info
```

`-d` 让两个主程序持续等待。`--hostname` 让第一个实例看到 one，第二个看到 two。两次 exec 启动不同的临时进程，请把它们各自的 PID 和 pid 那一整行分别记下。宿主本机使用 Docker Desktop 时实际引擎可能在 Linux 虚拟机里，以下比较应在同一个引擎和内核环境下进行。

| 观察对象 | 两次进入 shelf-a | 对照 shelf-b |
| --- | --- | --- |
| `pid=...` | 是不同的临时检查进程，数值可能改变 | 数字有可能与前一容器重合 |
| `pid:[...]` | 表示同一 PID 命名空间，应相同 | 默认隔离时应不同 |
| `uts:[...]` 和主机名 | 同一份主机名视图 one | 另一份视图 two |
| `net:[...]` | 共享此实例的网络 | 另一个独立网络视图 |

## 两种 pid 到底怎样读出来

打开 server.go。`os.Getpid()` 得到当前这个调用进程在其视图下的进程号。`[]string{"pid", "uts", "net", "mnt"}` 是四个字符串组成的切片。循环把 n 分别换成其中一个，`"/proc/self/ns/" + n` 拼出路径。`self` 代表正在查看自身的程序，`ns` 里有指向相应命名空间的特殊链接。`os.Readlink` 读取链接所指的文字，形如 `net:[4026532526]`。这个编号每台机器、每次创建都可能不同，适合本次对照，无需背下来。

镜像以 info 作为主命令运行时，当前程序可以是这个 PID 命名空间的第一个进程。用 exec 进入正在运行的服务器时，先前的服务器已是主进程，新来的 info 自然可能显示另一个 PID。

## 为什么都能监听 8080

两个实例有各自的网络视图。各自在自己的内部监听 8080，一般可以共存。若要同时让宿主访问，宿主同一地址上的同一个端口通常不能被两条发布规则同时占用，可以分配 18080、18081。Kubernetes 同一 Pod 里的容器通常共享网络，反而要避免抢用相同的监听地址与端口。

实验结束后执行 `docker stop shelf-a shelf-b`。命名空间决定许多对象在程序眼里是什么样子。限制消耗多少 CPU 和内存还要看下一节 cgroups。

<details>
<summary>判断题　两个容器里都能访问 127.0.0.1:8080，怎样判断它们是否在访问同一个服务？</summary>

地址中的 127.0.0.1 指当前网络视图本身。先确认是否共享网络命名空间，再检查实际监听进程和响应中的实例标识。本例 two 和 one 各自有自己的进程与网络空间，即使响应正文一样也无法说明请求跑到了同一进程。

</details>

[Linux 命名空间](https://man7.org/linux/man-pages/man7/namespaces.7.html)　·　[PID 命名空间](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html)

## 换个情况，自己判断

两个正在运行的 Linux 容器各自显示主进程 PID 为 1。怎样解释同一个数字出现两次？

- **A**　PID 为 1 就表示程序恰好只用一颗 CPU
- **B**　两个容器一定指向同一个运行中的程序实例
- **C**　进程号要结合所在的 PID 命名空间理解

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 C。** 不同命名空间各有进程编号视图。宿主侧可以用另外的编号区分这些进程。

**如果你选了 A**　进程编号用于标识进程。CPU 使用量和限制需要看资源统计与设置。

**如果你选了 B**　编号相等只说明各自在自己的视图里是 1，跨视图不能直接当唯一标识。

</details>

---

**继续动手**　[把书目服务装进镜像，再从容器里读出资源限制](../practice/02-docker/README.md)　·　[独立完成一道变式](../practice/02-docker/README.md#try-c0207)

**原始资料**　[man7.org](https://man7.org/linux/man-pages/man7/namespaces.7.html)　·　[Docker 文档](https://docs.docker.com/engine/network/port-publishing/)

[← Docker](docker.md)　·　[专题目录](README.md)　·　[cgroups →](cgroups.md)
