# PouchContainer 从一条 ps 命令看懂旧项目里的客户端和后台服务

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/04-pouch/README.md)　·　[独立练习](../practice/04-pouch/README.md#try-c0209)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Bash 引号、变量、管道和参数](basics/bash.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)

**需要时回看**　[Docker](docker.md)

旧项目里有一行 `pouch ps -a`，电脑上也装着 Docker。为什么同样是「看容器」，两边的结果未必一样？先分开三个对象。键盘输入的 pouch 是命令行客户端。接收请求的后台进程叫 pouchd。真正创建和运行容器还涉及运行时等组件。客户端问了哪个后台，决定了你看见的是谁管理的容器。

本篇面向阅读旧系统。配套参考官方 1.3.1 版本，实际构建了历史客户端并用本地测试程序提供列表接口，没有启动真实的旧版守护进程。

## 一条命令要传递哪些信息

把这几行放在一起读。前两条查看帮助，后两条是请求示意。需要执行后两条时用配套 client_lab.py，它会指定自己的临时测试地址，避免连接既有容器服务。

```text
pouch --help
pouch ps --help
pouch -H unix:///tmp/example.sock ps -q --no-trunc
pouch -H unix:///tmp/example.sock ps -q --no-trunc -a
```

`-H` 后面指定服务的连接端点。Unix 域套接字让同一台机器上的程序通过一个本地地址通信。这里的示意路径不会凭空产生可用服务。`ps` 要求列容器。`-q` 请求简洁显示，`--no-trunc` 不截短标识，`-a` 包括已经退出的实例。命令行帮助能正常显示，不能证明后台服务也在运行。

## 自己写一个列表选择器

先不装旧工具，在 `select_rows.py` 中写下几行，运行 `python select_rows.py`。这一步只复现测试程序的选择逻辑。

```python
from urllib.parse import urlsplit, parse_qs

rows = [{"Id":"a1", "State":"running"}, {"Id":"b2", "State":"exited"}]
for path in ["/v1.24/containers/json", "/v1.24/containers/json?all=true"]:
    query = urlsplit(path).query
    all_items = parse_qs(query).get("all") == ["true"]
    selected = rows if all_items else rows[:1]
    print([row["Id"] for row in selected])
```

`urlsplit` 把地址拆成路径、查询参数等部分，`.query` 取问号后面的内容。`parse_qs("all=true")` 得到 `{"all":["true"]}`，因为同一个名字可以出现多次，值放在列表里。第一次拿不到 all，条件为假，`rows[:1]` 只切出第一项。第二次选择两项。最终打印 `['a1']` 和 `['a1', 'b2']`。

只截取第一项依赖本次样本把唯一运行中的记录放在最前。若想处理任意顺序，可把 `rows[:1]` 改成 `[r for r in rows if r["State"] == "running"]`，再交换数据两项验证。

## 让真实客户端向自己的测试服务发请求

按配套 04-pouch 从已核验的官方源码构建 cli 子包。它使用临时 GOPATH 来适配旧项目布局。`go build -o` 指定输出位置，`PATH` 前面临时加上刚刚生成的命令目录。不要把练习环境永久配置为旧版本。

在 client_lab.py 中找 `UnixStreamServer(sock, ReadList)`。它在临时目录里等请求，`threading.Thread` 让服务可以一边等待，一边由主程序调用客户端。`subprocess.run([...])` 启动一个子进程，列表中每个字符串是一个参数。`*flags` 把传进来的列表逐项展开。第一次是空列表，第二次是 `["-a"]`。

运行 `python3 client_lab.py`，两次请求刚好对应上面两条路径。显示的长编号由测试程序构造，开头分别是 a 和 b。区别是 -a 变成了发往服务的查询条件，而 -q 和 --no-trunc 改变了本地输出。测试最后关闭服务并等待后台线程结束。

<details>
<summary>排查题　为什么能运行 pouch ps --help，却出现连接地址不存在？</summary>

帮助语句只需客户端自己解释参数。真正的 ps 要访问 -H 指定或默认的端点。先核对运行的是哪一份客户端、当前选择哪个练习套接字、对应的测试进程是否仍在运行。配套结束后会关闭临时套接字。不要把不明来源的旧客户端指向真实生产环境反复尝试。

</details>

[官方源码与项目说明](https://github.com/AliyunContainerService/pouch)　·　[1.3.1 版本](https://github.com/AliyunContainerService/pouch/releases/tag/1.3.1)

## 换个情况，自己判断

旧环境里执行 pouch ps -a 与 docker ps -a 得到不同清单。比较结果前应该先弄清什么？

- **A**　只要子命令都叫 ps，看到的就一定是同一份状态
- **B**　两个命令分别连接哪个后台服务，查看的实例范围是否一致
- **C**　只要能找到命令文件，就说明对应后台服务一定正在运行

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 相似命令可能在查询不同服务的运行记录。先确认客户端、服务与实例的对应关系。

**如果你选了 A**　子命令名字类似只能提示用途相似，不能证明数据来源相同。

**如果你选了 C**　客户端存在与后台服务是否启动、连接是否成功需要分别判断。

</details>

---

**继续动手**　[PouchContainer 从一条 ps 命令读懂客户端与守护进程](../practice/04-pouch/README.md)　·　[独立完成一道变式](../practice/04-pouch/README.md#try-c0209)

**原始资料**　[AliyunContainerService/pouch](https://github.com/AliyunContainerService/pouch)

[← cgroups](cgroups.md)　·　[专题目录](README.md)　·　[容器编排 →](orchestration.md)
