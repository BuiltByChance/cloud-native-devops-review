# 02　把书目服务装进镜像，再从容器里读出资源限制

[← 上一章](../01-vm/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-02)　·　[下一章 →](../03-kubernetes/README.md)

**验收目标**　能独立构建一个最小镜像，检查运行中容器的命名空间和资源配额，区分活着与可以接流量。

**实测**　Go 静态编译、Docker Engine 29.1.3、Buildx、Linux cgroup v2。实际构建和启动，核对 PID、UID、CPU、内存及 503 → 200

## 先定义服务的外部约定

<a id="learn-c0201"></a><a id="learn-c0204"></a><a id="learn-c0205"></a><a id="learn-c0206"></a>

<details>
<summary>先修回顾与原始资料 · 云原生 / 容器 / Docker / 镜像</summary>

**云原生（Cloud Native）**　围绕可扩展、可管理和可观测的系统组织应用与运维。借助松耦合组件、声明式接口与自动化，让变化可以被频繁验证和恢复。

[cncf/toc](https://github.com/cncf/toc/blob/main/DEFINITION.md)

**容器（Container）**　普通 Linux 容器以受隔离和资源约束的进程运行应用，共享宿主内核，拥有独立的文件系统视图和可配置的网络等环境。

[Docker 文档 · 1](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/)　·　[Docker 文档 · 2](https://docs.docker.com/engine/storage/)

**Docker**　围绕镜像构建、分发和容器运行提供工具。客户端向守护进程发出操作请求，镜像仓库保存并分发可复用的制品。

[Docker 文档 · 1](https://docs.docker.com/engine/)　·　[Docker 文档 · 2](https://docs.docker.com/reference/cli/docker/image/build/)

**镜像（Image）**　容器启动所用的只读文件系统层和运行配置。镜像层可以复用，运行实例另有自身状态，镜像可通过标签或内容摘要引用。

[Docker 文档 · 1](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-an-image/)　·　[Docker 文档 · 2](https://docs.docker.com/reference/cli/docker/image/pull/#pull-an-image-by-digest-immutable-identifier)

</details>

书目服务有三个路径。`/books` 返回固定书目，`/live` 表示进程能响应，`/ready` 在预热期内返回 503，之后返回 200。云原生设计在这里落到几个能验证的决定上。交付同一个可追溯的镜像，运行参数由环境注入，进程可替换，服务通过探测暴露就绪状态。在第 03 章把目标副本数交给控制器。

用 Linux x86-64、Go 及可使用的独立 Docker Engine 实验环境。确认 `docker context show` 指向自己准备的本地实验引擎。本章目录提供完整 [server.go](server.go)，只依赖标准库，无需拉取基础镜像。其他架构要让编译目标和运行平台一致。

```sh
CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -trimpath -o shelf server.go
./shelf info
docker build --network=none -t book-shelf:1 .
docker image inspect book-shelf:1 --format '{{.Config.User}} {{.Config.Entrypoint}}'
```

**[Dockerfile](Dockerfile)**

```
FROM scratch
COPY shelf /shelf
USER 65532:65532
EXPOSE 8080
ENTRYPOINT ["/shelf"]
```

镜像保存文件层和默认启动配置。`FROM scratch` 从空文件系统起步，COPY 放入静态可执行文件，数字用户避免依赖 /etc/passwd。`EXPOSE` 描述端口，不会主动在宿主上监听。容器是运行实例，有自己的进程与运行时设置。本例开启只读根文件系统。镜像标签可被重新指向，发布流程应记录不可变摘要。空基础也意味着没有 sh、curl、包管理器和默认 CA 文件。若应用要外连 HTTPS，需要另外准备相应信任材料。

## 看清隔离与配额

<a id="learn-c0207"></a><a id="learn-c0208"></a>

<details>
<summary>先修回顾与原始资料 · Namespaces / cgroups</summary>

**Namespaces（Linux 命名空间）**　将特定全局资源的可见视图分隔开。PID、网络和挂载命名空间分别影响可见进程、网络栈和挂载点等。

[man7.org](https://man7.org/linux/man-pages/man7/namespaces.7.html)　·　[Docker 文档](https://docs.docker.com/engine/network/port-publishing/)

**cgroups（Control Groups）**　Linux 内核按层级组织进程，并通过控制器统计、分配和限制 CPU、内存等资源。子组受到祖先组约束。

[docs.kernel.org](https://docs.kernel.org/admin-guide/cgroup-v2.html)

</details>

```sh
docker run --rm --network=none --read-only --memory=64m --cpus=0.50 \
  --hostname book-one book-shelf:1 info
```

| 观察项 | 实测值或比较方式 | 解释 |
| --- | --- | --- |
| pid 与 uid | pid=1、uid=65532 | 当前程序是这个 PID 命名空间的入口进程，按非 root 用户运行 |
| uts、net、mnt、pid | 对照两次 info 输出中的编号 | 分别表示主机名、网络、挂载点与进程编号的独立视图，数字随环境变化 |
| memory.max | 67108864 | cgroup v2 为该组设置 64 MiB 内存上限，不能把它当作已使用量 |
| cpu.max | 50000 100000 | 这个环境的每 100000 微秒周期里允许使用 50000 微秒 CPU 时间，不能由此推出绑定了某半个核心 |

命名空间决定进程能看到哪些对象。cgroups 对一组进程统计及限制资源。容器共享运行引擎所在的 Linux 内核，而上一章的来宾启动自己的内核。使用 Docker Desktop 时，宿主终端与引擎可能位于不同系统，比较命名空间编号前先确认视角。若没有 memory.max 或 cpu.max，核对 cgroup 版本、控制器及当前运行环境。交换空间限制是另一项能力，本实验没有验证它。

## 启动一个会预热的实例

给本次练习用一个未占用的名字。只在容器内向自身回环发请求，`--network=none` 无须发布任何端口。下面第一条检查在 5 秒内执行应退出 1，把它当作预期结果。若手工输入很慢，把预热改成 30s 再观察。

```sh
docker run -d --rm --name shelf-test --network=none --read-only \
  --memory=64m --cpus=0.50 -e READY_DELAY=5s book-shelf:1
docker exec shelf-test /shelf check
sleep 5
docker exec shelf-test /shelf check
docker stop shelf-test
```

预期先看到 `503 warming`，再看到 `200 ready`。停止后该临时容器由 --rm 清理，镜像仍可用于下一章。若报 exec format error，核对 GOARCH、镜像平台和引擎架构。若 /shelf 明明存在却提示找不到，检查是否编成了需要动态加载器的程序。镜像里没有 shell，直接运行 `/shelf info`。

**[server.go](server.go)**

```go
package main

import (
	"fmt"
	"io"
	"log"
	"net/http"
	"os"
	"strings"
	"time"
)

func info() {
	host, _ := os.Hostname()
	fmt.Printf("pid=%d host=%s uid=%d\n", os.Getpid(), host, os.Getuid())
	for _, n := range []string{"pid", "uts", "net", "mnt"} {
		v, _ := os.Readlink("/proc/self/ns/" + n)
		fmt.Println(n, v)
	}
	for _, n := range []string{"memory.max", "cpu.max"} {
		if v, err := os.ReadFile("/sys/fs/cgroup/" + n); err == nil {
			fmt.Println(n, strings.TrimSpace(string(v)))
		}
	}
}

func main() {
	if len(os.Args) > 1 {
		switch os.Args[1] {
		case "info":
			info()
			return
		case "check":
			client := http.Client{Timeout: 2 * time.Second}
			resp, err := client.Get("http://127.0.0.1:8080/ready")
			if err != nil {
				log.Fatal(err)
			}
			defer resp.Body.Close()
			b, _ := io.ReadAll(io.LimitReader(resp.Body, 256))
			fmt.Printf("%d %s", resp.StatusCode, b)
			if resp.StatusCode != 200 {
				os.Exit(1)
			}
			return
		default:
			log.Fatal("expected info or check")
		}
	}
	delay := 2 * time.Second
	if x := os.Getenv("READY_DELAY"); x != "" {
		v, err := time.ParseDuration(x)
		if err != nil || v < 0 {
			log.Fatal("bad READY_DELAY")
		}
		delay = v
	}
	readyAt := time.Now().Add(delay)
	mux := http.NewServeMux()
	mux.HandleFunc("/live", func(w http.ResponseWriter, r *http.Request) {
		fmt.Fprintln(w, "alive")
	})
	mux.HandleFunc("/ready", func(w http.ResponseWriter, r *http.Request) {
		if time.Now().Before(readyAt) {
			http.Error(w, "warming", http.StatusServiceUnavailable)
			return
		}
		fmt.Fprintln(w, "ready")
	})
	mux.HandleFunc("/books", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		fmt.Fprintln(w, `[{"id":17,"title":"Blue Sea"}]`)
	})
	srv := http.Server{Addr: ":8080", Handler: mux, ReadHeaderTimeout: 3 * time.Second}
	log.Fatal(srv.ListenAndServe())
}
```

## 独立改写

给输出增加由环境变量指定的版本号。同一个镜像启动两个实例，分别设置不同主机名和预热时间。两份服务应该共享镜像，看到不同 UTS 视图，且在同一观察时刻可以一个 ready、另一个仍 warming。再把 CPU 上限改成 0.25，使用同一周期时应观察到配额约为之前的一半。

[Dockerfile](https://docs.docker.com/reference/dockerfile/) · [docker run](https://docs.docker.com/reference/cli/docker/container/run/) · [Linux namespaces](https://man7.org/linux/man-pages/man7/namespaces.7.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [CNCF 定义](https://github.com/cncf/toc/blob/main/DEFINITION.md)

---

[← 上一章](../01-vm/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-02)　·　[下一章 →](../03-kubernetes/README.md)
