# 镜像里到底有什么，逐行读完五行 Dockerfile

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/02-docker/README.md)　·　[独立练习](../practice/02-docker/README.md#try-c0206)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[Bash 引号、变量、管道和参数](basics/bash.md)　·　[Go 函数、返回值与条件](basics/go.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

**需要时回看**　[容器](container.md)

同事拿到你的程序，第一次能启动，第二次却说找不到可执行文件。只发一份代码，接收者还得知道用什么工具编译、把文件放在哪里、以哪个用户运行、默认执行哪条命令。镜像把运行要用的文件系统内容与启动配置放在一份可以分发的制品中。

## 把三个容易混淆的名字分开

Dockerfile 是一份给构建工具读的说明。镜像是按照说明得到的一份结果，按内容组织成若干只读文件层并带有配置。容器是从它创建出的一个运行实例。修改 Dockerfile 并不会改变已经构建的旧镜像，更不会自动替换已经在运行的实例。

打开配套 02-docker，找到 server.go、Dockerfile 和 .dockerignore。先读 Dockerfile 原文。

```dockerfile
FROM scratch
COPY shelf /shelf
USER 65532:65532
EXPOSE 8080
ENTRYPOINT ["/shelf"]
```

1. `FROM scratch` 从空的文件系统起步。这里的 scratch 是特殊起点。不会凭空装上 Linux 命令、包管理器、证书库或 Bash。Linux 内核由运行环境提供。
2. `COPY shelf /shelf` 左边是构建输入里的文件，右边是镜像内的绝对路径。注意左边没有 .go。要先把源码编译成文件 shelf。镜像启动时无需现场编译。
3. `USER 65532:65532` 指定默认用哪个数字用户 ID 和组 ID 运行程序。冒号前后分别是用户和组。本例只需要普通权限。
4. `EXPOSE 8080` 记录服务期望使用的端口。它不会让程序自动监听，也没有把宿主的 8080 转发给容器。监听由 Go 代码完成，端口发布由运行时配置完成。
5. `ENTRYPOINT ["/shelf"]` 用 JSON 数组直接指定程序，数组第一项是可执行文件路径。运行时若再给 info 参数，实际执行的就是 `/shelf info`。这里不需要先启动一个 shell。

## 先编译一份能放进去的文件

在配套说明指定的 Linux x86-64 环境、有 Go 的终端进入 02-docker，执行这一行。其他系统可在 Bash 下交叉编译相同目标，生成物仍给 Linux amd64 使用。

```bash
CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -trimpath -o shelf server.go
```

前面三个赋值只给后面这次命令提供环境。这里禁用 cgo，选择 Linux 和 amd64，配合只依赖 Go 标准库的源码得到不需要镜像内动态加载器的程序。`go build` 负责编译，`-trimpath` 减少构建机文件路径进入生成物，`-o shelf` 指定输出名。不要把任意依赖系统库的应用都假定成这种单文件形式。

`.dockerignore` 的星号先排除无关文件，两行以感叹号开头的规则让 shelf 和 Dockerfile 重新包含在构建上下文中。上下文是构建器可用的输入文件范围。最小化它有助于避免把不相关的大文件或私有配置传给构建器。

## 验证配置，而不是猜镜像内容

在仅供练习的本机 Docker 引擎上，确认 `docker context show` 指向这次环境，再在同一目录执行。

```sh
docker build --network=none -t book-shelf:1 .
docker image inspect book-shelf:1 --format '{{.Config.User}} {{.Config.Entrypoint}}'
```

最后的点是当前目录。`-t` 给构建结果一个人能读的名字，`book-shelf` 是仓库名，冒号后的 1 是标签。inspect 里的两组双花括号是 Docker 使用的输出模板，各取一个配置字段。此例得到 `65532:65532 [/shelf]`。

一个标签能被重新指向其他镜像。需要精确复现已发布内容时，记录注册表中的仓库名与内容摘要，例如形如 `仓库名@sha256:摘要` 的引用。不要把示意文字当作可运行的地址。部署者还要核对目标平台，以及拿到的摘要是否对应自己审查过的制品。

<details>
<summary>排错　镜像里只有 /shelf。为什么尝试运行 sh、curl 或一个依赖动态库的程序可能失败？</summary>

空基础里没有安装这些文件。即使二进制路径存在，也可能缺少它要求的动态加载器。还要核对处理器架构。配套用 `/shelf check` 自带的检查功能，避免依赖额外工具。若程序确实需要证书、时区资料或动态库，应显式准备合适的运行环境。

</details>

[Dockerfile 参考](https://docs.docker.com/reference/dockerfile/)　·　[构建上下文](https://docs.docker.com/build/concepts/context/)　·　[以摘要固定镜像](https://docs.docker.com/reference/cli/docker/image/pull/#pull-an-image-by-digest-immutable-identifier)

## 换个情况，自己判断

修改了 Dockerfile 中的默认启动程序，电脑上原有容器仍然执行老程序。怎样让修改真正参与下一次验证？

- **A**　重新构建新版本镜像，并从这份新镜像创建练习容器
- **B**　只保存 Dockerfile 就能改掉已经启动的进程
- **C**　给旧容器改名就能重新读取本地 Dockerfile

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 A。** Dockerfile 是构建说明。镜像由构建生成，已有容器也不会随说明文件的保存自动改用新镜像。

**如果你选了 B**　保存文本没有进行构建，也没有触及已运行实例的入口。

**如果你选了 C**　容器名用来定位实例，改名没有替换它依赖的镜像或程序。

</details>

---

**继续动手**　[把书目服务装进镜像，再从容器里读出资源限制](../practice/02-docker/README.md)　·　[独立完成一道变式](../practice/02-docker/README.md#try-c0206)

**原始资料**　[Docker 文档 · 1](https://docs.docker.com/build/concepts/dockerfile/)　·　[Docker 文档 · 2](https://docs.docker.com/reference/cli/docker/image/pull/#pull-an-image-by-digest-immutable-identifier)

[← 容器](container.md)　·　[专题目录](README.md)　·　[Docker →](docker.md)
