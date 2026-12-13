# 容器启动时运行了什么，为什么这个容器一秒就退出

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/02-docker/README.md)　·　[独立练习](../practice/02-docker/README.md#try-c0204)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[Bash 引号、变量、管道和参数](basics/bash.md)　·　[Go 函数、返回值与条件](basics/go.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

**需要时回看**　[虚拟机](virtual-machine.md)　·　[云原生](cloud-native.md)

你在终端运行一个程序，程序输出几行信息就退出。另一个程序打开一个端口，持续等待请求。把它们放进容器，仍然会有这两种运行方式。容器能给程序提供一套相对独立的文件、进程和网络视图，并可以设置资源限制。要理解它的生命周期，先找出启动时真正运行的那个程序。

## 先观察普通程序怎样结束

新建 `lifetime.py`，在文件所在目录的终端运行 `python lifetime.py info`，再运行 `python lifetime.py serve`。

```python
import os
import sys
import time

mode = sys.argv[1] if len(sys.argv) > 1 else "info"
print("pid", os.getpid(), "mode", mode)
if mode == "serve":
    for remaining in [3, 2, 1]:
        print("working", remaining)
        time.sleep(1)
print("finished")
```

`sys.argv` 是程序启动时收到的文字列表，下标 0 通常是文件名，下标 1 是我们额外输入的第一个参数。若列表长度只有 1，条件表达式会改用 info。`os.getpid()` 取当前进程的编号。`time.sleep(1)` 让程序暂停一秒。

第一次很快显示 finished，第二次还能看见三次 working，稍后也结束。这里的 serve 只模拟进程继续工作的时间，还没有监听端口。两次运行都没有创建容器。先确认「程序正常完成后会退出」这件事，才能看懂下一步。

## 把同一份程序交给容器运行

镜像保存启动需要的文件及默认设置。由它创建出来的每份具体实例叫容器。配套的书目镜像只有一份 /shelf 可执行文件，它根据有没有额外参数选择工作方式。

| 启动的程序 | 主要行为 | 正常情况下看见什么 |
| --- | --- | --- |
| `/shelf info` | 读取 PID、用户、资源等，打印并返回 | 很快结束 |
| `/shelf` | 在容器中监听 8080，等待请求 | 进程保持运行 |
| `/shelf check` | 向容器自己的 /ready 发一次请求 | 打印结果再结束 |

主进程退出，容器的这一次运行就结束。是否随后再次启动还取决于重启策略。`docker exec` 可以给**正在运行的**容器临时增加一个检查进程。检查进程自己退出不会让一直监听的主进程退出。若用 info 启动，容器已经结束，再 exec 就没有正在运行的目标。

## 里面的文件和地址从哪里来

这套 Linux 容器和运行它的 Linux 主机使用同一个内核。它可以有不同的进程编号视图、挂载目录和网络。前一课中的虚拟机则启动了来宾自己的内核。Windows 或 macOS 上使用 Docker Desktop 时，Linux 容器可能运行在它管理的 Linux 虚拟机里，要辨别自己当前站在哪一侧。

通常每个容器会在共享的镜像层上拥有自己的可写层。停止后重新启动同一个容器，与删除它后另建一个容器，对这份可写层的影响不同。移除容器后，依赖这层保存的新增文件也随之丢失。需要长期保存的数据可以用独立卷、受控挂载或外部存储。配套实验明确将根文件系统设成只读，服务本身不依赖写入这里。

同样，容器内的 `127.0.0.1` 是它自己所在的网络视图。服务在里面监听 8080，需要从外面访问时还要配置网络连接和端口发布。本章特意只在内部执行 check，避免对外开放端口。

<details>
<summary>练习　容器一启动就从列表里消失，如何判断正常结束还是配置错误？</summary>

先找实际入口命令。若它只执行 info，预期打印后退出。排查时可在隔离练习目录暂时省去自动移除选项，查看这次测试容器的退出状态与日志。若入口是长时间运行的 /shelf，却因为 READY_DELAY 写成无效时长而退出，需要修复配置。保留的临时容器也应在确认身份后清理。

</details>

[容器的生命周期](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/)　·　[容器存储与卷](https://docs.docker.com/engine/storage/)

## 换个情况，自己判断

容器执行 /shelf info，打印出环境信息，很快以退出码 0 停止。第一步应该怎么判断？

- **A**　镜像一定已经随程序退出而损坏
- **B**　核对入口是否是一次性任务
- **C**　容器只要退出就证明程序崩溃了

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 容器的主进程完成后容器可以结束。短任务正常结束与持续提供网络服务是两种不同预期。

**如果你选了 A**　一次实例运行结束通常不会把启动它所用的只读镜像内容改坏。

**如果你选了 C**　正常完成也会退出。还要核对命令用途、状态码和输出。

</details>

---

**继续动手**　[把书目服务装进镜像，再从容器里读出资源限制](../practice/02-docker/README.md)　·　[独立完成一道变式](../practice/02-docker/README.md#try-c0204)

**原始资料**　[Docker 文档 · 1](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/)　·　[Docker 文档 · 2](https://docs.docker.com/engine/storage/)

[← 云原生](cloud-native.md)　·　[专题目录](README.md)　·　[镜像 →](image.md)
