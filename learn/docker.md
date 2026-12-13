# Docker 从构建镜像到分清「运行中」「已就绪」「已退出」

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/02-docker/README.md)　·　[独立练习](../practice/02-docker/README.md#try-c0205)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[Bash 引号、变量、管道和参数](basics/bash.md)　·　[Go 函数、返回值与条件](basics/go.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

[先猜结果，再一步步核对](walk.md#walk-ports)

**需要时回看**　[容器](container.md)　·　[镜像](image.md)　·　[Go 语言](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/go.md)

目标是在隔离的本机环境启动一份书目服务，故意让它用几秒钟预热。你要看到它从 503 变成 200，最后停掉自己的练习实例。如果只是照抄 run 命令，有两个问题很难回答。镜像名之后的 info 是谁读的？为什么服务明明运行了，宿主浏览器却连接不上？

## 先连对引擎

Docker 命令行客户端把请求交给 Docker Engine 的守护进程处理。后者管理镜像、容器和网络。终端里找得到 docker 这个程序，只说明你能启动客户端。

按 [官方安装方式](https://docs.docker.com/engine/install/) 准备仅供实验的 Linux 环境和 Docker Engine。本例目标是 Linux amd64，使用 Bash 和 Go。用 `docker context show` 看所选环境，再用 `docker version` 检查 Client 和 Server 两部分。若意外指到远程主机或共享业务环境，先停止本次操作，回到自己准备的练习引擎。以下命令都以配套 02-docker 为工作目录。

## 第一步，从源码得到镜像

```bash
CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -trimpath -o shelf server.go
docker build --network=none -t book-shelf:1 .
docker image inspect book-shelf:1 --format '{{.Config.User}} {{.Config.Entrypoint}}'
```

第一行生成运行文件，第二行以当前目录为输入读取 Dockerfile 进行构建。这里没有需要下载的基础层，构建时关闭网络。第三行看到默认用户和入口 `65532:65532 [/shelf]`。如果 COPY 找不到文件，先检查当前目录是否有刚刚编译出的 shelf，确认没有误用源码文件名。

## 第二步，运行一个只负责自我介绍的实例

```bash
docker run --rm --network=none --read-only --memory=64m --cpus=0.50 \
  --hostname book-one book-shelf:1 info
```

反斜线表示下一行还是这条命令。把完整命令从镜像名处分成两段。

- `docker run` 创建并启动新容器。镜像名前面的选项归 Docker 解释。`--rm` 在退出后移除这次容器，`--network=none` 不接外部网络，`--read-only` 让根文件系统只读。另有内存、CPU 上限和主机名。
- 镜像名 `book-shelf:1` 选定运行文件与配置。名字后面的 `info` 会作为参数交给镜像入口 /shelf。源码中 `len(os.Args) > 1` 判断是否有额外参数，`switch os.Args[1]` 根据第一个参数选分支。匹配 info 后打印状态并 return。

你会看到 pid、host、uid 等值，随后提示符重新出现。这个程序完成了任务。此时 `docker ps` 找不到它很合理，它已退出并自动移除。刚才构建的镜像还在。

## 第三步，运行真正等待请求的服务

确认没有别的实例占用 shelf-test 名字。以下在同一个 Bash 窗口逐行运行，第一条 check 尽量在 5 秒内执行，来不及可把 5s 改成 30s 并同步延长等待。

```bash
docker run -d --rm --name shelf-test --network=none --read-only \
  --memory=64m --cpus=0.50 -e READY_DELAY=5s book-shelf:1
docker ps --filter name=shelf-test
docker exec shelf-test /shelf check
sleep 5
docker exec shelf-test /shelf check
```

`-d` 让容器在后台运行。`--name` 取一个便于查找的名字。`-e` 把环境变量交给进程。这次镜像名后没写 info，于是 Go 进入启动服务器的分支。它用 `time.ParseDuration` 读出时长，记住何时完成预热。

`docker exec` 在已有的运行中容器里新增一个短命进程。第一个参数 shelf-test 指目标容器，后面的 /shelf 是里面的程序路径，check 是这个程序的参数。check 分支向**同一个网络空间中的** `http://127.0.0.1:8080/ready` 请求状态。

| 时刻 | 观察值 | 从哪行代码来的 |
| --- | --- | --- |
| 尚在准备 | 503 warming，检查退出码 1 | 当前时刻早于 readyAt，返回服务暂不可用 |
| 预热完成 | 200 ready，检查退出码 0 | 已到时间，正常响应 |

第一条 check 失败正是要观察的事件。如果特别快，服务还没开始监听时也可能看到连接失败，稍后在预热结束前再试。若在启用了 `set -e` 的脚本里做，要明确处理这次预期的非零退出状态。主服务还在运行，因此第二次能再发请求。

## 第四步，查看并收尾

```bash
docker logs shelf-test
docker exec shelf-test /shelf info
docker stop shelf-test
docker image inspect book-shelf:1 --format '{{.Id}}'
```

logs 查看主进程送往标准输出和错误流的内容。本例没有主动记录每个请求，日志空白也可能正常。exec 的 info 是另外一个进程，所以这里的 PID 可以大于 1。stop 结束指定的练习容器，自动移除后仍可 inspect 镜像，后续编排课还要用它。

## 如何让宿主浏览器也能看书

上一个实例为了只观察内部通信选择了 none 网络。先停掉它。若要从宿主访问，在自己的本机引擎中改用下面的独立实例，确保 18080 空闲。

```bash
docker run -d --rm --name shelf-web --read-only -p 127.0.0.1:18080:8080 book-shelf:1
```

`-p` 后从左到右是宿主监听地址、宿主端口、容器端口。打开 `http://127.0.0.1:18080/books` 看编号 17。如果地址和端口没问题但程序启动立刻失败，查看配置、架构与入口。练完执行 `docker stop shelf-web`。这里的 /books 自身没有拒绝预热期流量，真实流量是否应送进来由就绪机制等另行决定。

<details>
<summary>独立操作　不改镜像，让两份实例一个等待 2 秒，一个等待 30 秒。</summary>

复制第三步的 run，分别改成未占用的新名字与不同的 READY_DELAY。在两份都启动约 5 秒时，分别用 `docker exec 对应名称 /shelf check`。应看到一份 ready、一份 warming。确认两份使用相同镜像后分别停止自己的实例。变化发生在运行配置，镜像不需要重新构建。

</details>

[创建和运行容器](https://docs.docker.com/reference/cli/docker/container/run/)　·　[在已有容器内执行命令](https://docs.docker.com/reference/cli/docker/container/exec/)　·　[端口发布](https://docs.docker.com/engine/network/port-publishing/)

## 换个情况，自己判断

本机将 18080 发布到容器 8080，进程已启动，准备端点暂时返回 503。几秒后同一地址返回 200。如何解释？

- **A**　必须把本机端口也改成 8080，两个数字不同就无法转发
- **B**　503 表明请求根本没有到达任何能说 HTTP 的程序
- **C**　端口映射已经能传回响应，应用的准备状态随后才改变

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 C。** 503 说明已有 HTTP 答复。程序预热完成前仍可主动表示当前不适合接业务请求。

**如果你选了 A**　发布规则允许两边使用不同端口。当前已经通过 18080 获得答复。

**如果你选了 B**　完全无法连接通常拿不到这样的 HTTP 响应。这里要结合准备端点自己的逻辑。

</details>

---

**继续动手**　[把书目服务装进镜像，再从容器里读出资源限制](../practice/02-docker/README.md)　·　[独立完成一道变式](../practice/02-docker/README.md#try-c0205)

**原始资料**　[Docker 文档 · 1](https://docs.docker.com/engine/)　·　[Docker 文档 · 2](https://docs.docker.com/reference/cli/docker/image/build/)

[← 镜像](image.md)　·　[专题目录](README.md)　·　[Namespaces →](namespaces.md)
