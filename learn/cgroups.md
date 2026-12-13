# cgroups 怎样从两个数字读出 CPU 和内存上限

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/02-docker/README.md)　·　[独立练习](../practice/02-docker/README.md#try-c0208)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[Bash 引号、变量、管道和参数](basics/bash.md)　·　[Go 函数、返回值与条件](basics/go.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

**需要时回看**　[Namespaces](namespaces.md)　·　[Docker](docker.md)

一份书目服务和其他程序共用一台机器。怎样记录这组进程用了多少资源，又怎样给它设上限？Linux 控制组，常写为 cgroups，可以把进程组织成层次结构，并通过不同控制器管理内存、CPU 等资源。前面看到的不同主机名和进程编号无法回答「还能用多少内存」。

## 从一条已有命令找数字

在只有练习数据、使用 Linux cgroup v2 的 Docker 环境，用上篇建立的镜像运行。它只读取自身信息后退出。

```bash
docker run --rm --network=none --memory=64m --cpus=0.50 book-shelf:1 info
```

输出中关注两行。本次单机测试实际读到下面的内容。其他系统可能有不同的 CPU 周期。

```text
memory.max 67108864
cpu.max 50000 100000
```

打开 server.go 找到 `os.ReadFile("/sys/fs/cgroup/" + n)`。n 依次换成 memory.max 和 cpu.max。操作系统把这部分设置显示成可读的文件。if 判断 `err == nil` 成立才打印。没有看到这两行时，先核对是否是 Linux cgroup v2、对应的控制器是否启用、在这个进程视角下文件是否可见。

## 先算内存

`--memory=64m` 在本例得到 64 MiB。1 MiB 等于 1024 乘 1024 字节，64 倍就是 67108864 字节。`memory.max` 是设置的硬限制，表达资源边界。读当前记录的用量应看 `memory.current` 等信息。进程达到上限时内核可能尝试回收内存，在无法满足申请时可能触发组内内存不足处理。交换空间另有配置。本练习不通过耗尽内存来做验证。

## 两个 CPU 数字为什么相除

`cpu.max` 的第一项是该组在一个周期内可用的 CPU 时间额度，第二项为周期，单位均为微秒。本例每 100000 微秒允许使用 50000 微秒，约为一颗逻辑 CPU 持续满载能力的一半。它可以在周期前段集中使用，后面被限制。并没有保证始终能拿到这一份计算能力，也没有指定只绑定到某半颗 CPU 上。

试用 Python 自己换算一遍。保存为 `budget.py`，运行 `python budget.py`。

```python
memory = "67108864"
cpu = "50000 100000"
quota, period = cpu.split()
print(int(memory) / (1024 * 1024))
if quota == "max":
    print("no local quota")
else:
    print(int(quota) / int(period))
```

`split()` 按空白分成两段文字，左边两个变量依次接收。先判断第一项是否为 max 再转整数，因为 max 表示这一层没设置同样的数值限制。上级控制组和实际硬件仍可能限制资源。输出 64.0 和 0.5。

<details>
<summary>改写题　把内存改为 128m、CPU 改成 0.25。若第二项仍是 100000，应如何核对？</summary>

内存对应 134217728 字节，第一项 CPU 额度约为 25000。若第二项改变，则比较二者的比值。改设置后重跑 info，不需要让程序真的用满 CPU。Kubernetes 中还会遇到 requests，它参与调度时的资源判断，不能与运行上限 limits 混为一谈。

</details>

[内核 cgroup v2 文档](https://docs.kernel.org/admin-guide/cgroup-v2.html)　·　[Docker 资源约束](https://docs.docker.com/engine/containers/resource_constraints/)

## 换个情况，自己判断

cgroup v2 中 cpu.max 显示 25000 100000。忽略更严格的上级约束，如何读这两个数？

- **A**　每个周期内可用 25000 微秒的 CPU 时间
- **B**　进程已经连续运行了 25000 秒
- **C**　系统承诺每时每刻都为它保留四分之一资源

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 A。** 每 100000 微秒的周期内可用 25000 微秒 CPU 时间。两者相除得 0.25，长期上限约为一个逻辑 CPU 满载能力的四分之一。

**如果你选了 B**　这里是额度和周期的配置值，都以微秒计量，并非累计运行时间。

**如果你选了 C**　上限用于限制可用量。它本身没有承诺最低可得份额或固定的执行时刻。

</details>

---

**继续动手**　[把书目服务装进镜像，再从容器里读出资源限制](../practice/02-docker/README.md)　·　[独立完成一道变式](../practice/02-docker/README.md#try-c0208)

**原始资料**　[docs.kernel.org](https://docs.kernel.org/admin-guide/cgroup-v2.html)

[← Namespaces](namespaces.md)　·　[专题目录](README.md)　·　[PouchContainer →](pouchcontainer.md)
