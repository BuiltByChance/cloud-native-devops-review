# 04　PouchContainer 从一条 ps 命令读懂客户端与守护进程

[← 上一章](../03-kubernetes/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-04)　·　[下一章 →](../05-iac/README.md)

**验收目标**　能在隔离环境构建客户端，解释 ps 与 ps -a 的请求差异，读懂旧项目里的镜像、容器和运行时操作。

**部分实测**　从 PouchContainer 1.3.1 源码构建真实 CLI，核对七个子命令帮助并通过本机 Unix 套接字验证 ps 参数。列表响应由测试程序提供，没有运行历史版 pouchd

<details>
<summary>本章文件 · 1 份</summary>

- [client_lab.py](client_lab.py)

</details>

<a id="learn-c0209"></a>

**先读懂这一步**　[PouchContainer](../../learn/pouchcontainer.md)

<details>
<summary>先修回顾与原始资料 · PouchContainer</summary>

**PouchContainer**　阿里开源的容器引擎项目，提供容器与镜像管理能力，项目材料讨论富容器、运行时和与编排系统的集成。

[AliyunContainerService/pouch](https://github.com/AliyunContainerService/pouch)　·　[独立练习](#try-c0209)

</details>

接手旧脚本时，先区分正在使用的工具、连接的端点、守护进程和镜像。PouchContainer 的命令行程序叫 pouch，默认连接本机的 pouchd 套接字。CLI 能输出 help 并不能证明后端能拉镜像、创建容器或执行命令。本章可在没有旧守护进程的机器上做一次真实的请求观察。

## 从源码得到历史版本的命令行

使用独立 Linux 临时环境、Go 1.22 与 Python 3。获取 [官方 1.3.1 版本](https://github.com/AliyunContainerService/pouch/releases/tag/1.3.1) 的源码归档。把 POUCH_SOURCE 设为已核对的本地 tar.gz 路径。在当前章节目录使用下面的新临时 GOPATH，仅构建 cli 子包。项目已迁移托管位置，Go 导入路径仍用旧命名空间。旧依赖通过随源码提供的 vendor 解析。整个实验不要求全局安装，也不需要连接 Docker 或 Pouch 的实际服务。

```sh
export GOPATH="$(mktemp -d /tmp/pouch-study.XXXXXXXX)"
mkdir -p "$GOPATH/src/github.com/alibaba/pouch" "$GOPATH/bin"
tar -xzf "$POUCH_SOURCE" --strip-components=1 -C "$GOPATH/src/github.com/alibaba/pouch"
GO111MODULE=off CGO_ENABLED=0 go build -p=1 -o "$GOPATH/bin/pouch" github.com/alibaba/pouch/cli
export PATH="$GOPATH/bin:$PATH"
pouch --help
pouch ps --help
pouch run --help
python3 client_lab.py
```

## 让两个请求自己说明问题

**[client_lab.py](client_lab.py)**

```python
"""用自己的临时 Unix 套接字给历史 Pouch CLI 提供两份只读列表。"""
from http.server import BaseHTTPRequestHandler
from socketserver import UnixStreamServer
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit
import json
import subprocess
import threading

rows = [
    {"Id":"a"*64, "Names":["/book"], "State":"running", "Status":"Up",
     "Image":"demo/book:1", "Created":1700000000, "HostConfig":{"Runtime":"runc"}},
    {"Id":"b"*64, "Names":["/batch"], "State":"exited", "Status":"Exited (0)",
     "Image":"demo/batch:1", "Created":1700000001, "HostConfig":{"Runtime":"runc"}}
]

class ReadList(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path)
        if not path.path.endswith("/containers/json"):
            self.send_error(404)
            return
        all_items = parse_qs(path.query).get("all") == ["true"]
        payload = json.dumps(rows if all_items else rows[:1]).encode()
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, fmt, *args):
        print(fmt % args)

with TemporaryDirectory() as folder:
    sock = str(Path(folder) / "study.sock")
    with UnixStreamServer(sock, ReadList) as server:
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            def ids(flags):
                result = subprocess.run(
                    ["pouch","-H","unix://" + sock,"ps","-q","--no-trunc",*flags],
                    capture_output=True, text=True, timeout=8, check=True)
                print(result.stdout)
                return {v.strip() for v in result.stdout.splitlines() if v.strip()}
            current, every = ids([]), ids(["-a"])
            assert current == {"a"*64} and every == {"a"*64, "b"*64}
        finally:
            server.shutdown()
            worker.join()
```

测试程序只监听临时目录中的 Unix 套接字，每次都通过 -H 指向它。只实现 GET 列表，退出后关闭套接字。实际观察到以下请求。

| 命令核心参数 | CLI 实际请求路径 | 测试数据里的结果 |
| --- | --- | --- |
| `ps -q --no-trunc` | `/v1.24/containers/json` | 只输出运行中的 a 开头 ID |
| `ps -q --no-trunc -a` | `/v1.24/containers/json?all=true` | 输出运行中与已退出的两个完整 ID |

这里由响应端决定包含哪些容器。-a 被编码成查询参数，-q 与 --no-trunc 则改变客户端输出。ID 仅是样本，不要把它当成目标机上的真实对象。

## 在有旧版环境时如何继续

以下按 [官方 run 命令](https://github.com/AliyunContainerService/pouch/blob/master/docs/commandline/pouch_run.md) 与 [ps 命令](https://github.com/AliyunContainerService/pouch/blob/master/docs/commandline/pouch_ps.md) 说明。仅在已有授权、版本相符、无业务数据的独立历史环境操作。先用对应版本 --help 核对参数，用已审核且明确版本的本地 BusyBox 镜像设置 LAB_IMAGE，不向公共仓库上传任何内容。

1. 确认 POUCH_HOST 指向实验守护进程，执行 `pouch -H "$POUCH_HOST" ps -a`。检查示例容器名未被占用。若提示套接字不存在，先辨认端点或服务状态。
2. 已有镜像时执行 `pouch -H "$POUCH_HOST" run --name study-book "$LAB_IMAGE" echo hello`。任务型程序结束后不会长期保持运行。
3. 分别用 ps 与 ps -a 查找 study-book，再用 `pouch -H "$POUCH_HOST" inspect study-book` 看配置和退出状态，结合 `pouch -H "$POUCH_HOST" logs study-book` 判断是否有可用日志。日志行为还受驱动配置影响。
4. 仅确认这是自己创建的、已经退出的该容器后，才用 `pouch -H "$POUCH_HOST" rm study-book` 清理。容器名与镜像标签属于不同对象。

**练习**　删掉客户端参数 --no-trunc，观察 ID 长度。再删除测试响应中的第二条记录。预测两次请求是否仍有不同参数，为什么结果数可以相同。把命令映射到新运行环境时，需要重新核对端点、网络、挂载、资源限制与退出行为。

[官方实现](https://github.com/AliyunContainerService/pouch) · [容器列表客户端源码](https://github.com/AliyunContainerService/pouch/blob/1.3.1/client/container_list.go)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-c0209"></a>

### PouchContainer

用 PouchContainer 客户端对只读本地练习端点执行 ps 与 ps -a，说明多出的记录从哪里来。

<details>
<summary>核对做法与结果</summary>

检查请求路径 /v1.24/containers/json，第二次多了 all=true。核对返回记录的状态和客户端展示。只验证客户端协议，镜像拉取、创建和启动仍需要匹配的旧版守护进程。

[回看讲解](#learn-c0209)

</details>

---

[← 上一章](../03-kubernetes/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-04)　·　[下一章 →](../05-iac/README.md)
