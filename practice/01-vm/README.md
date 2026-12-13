# 01　让一台最小虚拟机自己报告内核、内存和第一个进程

[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-01)　·　[下一章 →](../02-docker/README.md)

**验收目标**　能构造一个最小 initramfs，指出虚拟机启动链上谁提供虚拟设备、谁执行内核、谁启动用户态进程。

**实测**　QEMU 8.2、TCG 软件仿真、Linux 6.8 x86-64、静态 BusyBox。实际启动、运行 PID 1、打印结果并关机。未启用 KVM 硬件加速

<details>
<summary>本章文件 · 2 份</summary>

- [boot.sh](boot.sh)
- [init](init)

</details>

<a id="learn-c0202"></a><a id="learn-c0203"></a>

**先读懂这一步**　[虚拟机](../../learn/virtual-machine.md)　·　[Hypervisor](../../learn/hypervisor.md)

<details>
<summary>先修回顾与原始资料 · 虚拟机 / Hypervisor</summary>

**虚拟机（Virtual Machine / VM）**　软件模拟出 CPU、内存、磁盘和网卡等硬件环境，来宾系统在其中运行自己的内核和用户程序。

[redhat.com](https://www.redhat.com/en/topics/virtualization/what-is-a-virtual-machine)　·　[独立练习](#try-c0202)

**Hypervisor（虚拟机监控程序）**　在物理资源和虚拟机之间提供虚拟硬件与隔离，协调 CPU 调度、内存映射和设备访问。可直接运行在硬件上，也可依托宿主系统。

[redhat.com](https://www.redhat.com/en/topics/virtualization/what-is-a-hypervisor)　·　[独立练习](#try-c0203)

</details>

## 先猜启动后会看到什么

本章给来宾一颗虚拟 CPU、384 MiB 内存、一个 Linux 内核和一份只含启动脚本与 BusyBox 的临时根文件系统。没有虚拟网卡、业务磁盘和外部服务。来宾报告的主机名为 guest-book，脚本会作为第一个用户进程运行。实验结束后回到原终端。

| 层 | 这里的对象 | 该层负责什么 |
| --- | --- | --- |
| 实体设备与宿主 | 运行 QEMU 的 Linux 环境 | 提供物理计算和存储资源 |
| 虚拟硬件 | QEMU 系统仿真 | 呈现虚拟 CPU、内存、串口等设备 |
| 来宾 | 指定的 Linux 内核 | 启动调度、内存管理、设备访问和进程 |
| 用户态 | initramfs 里的 /init | 挂载必要文件系统、打印状态、请求关机 |

Hypervisor 管理来宾的虚拟硬件与资源访问。常见的 Linux 组合用 KVM 通过硬件虚拟化执行虚拟 CPU，配合 QEMU 提供设备模型。本章指定 TCG，用软件翻译执行指令，即使没有 /dev/kvm 也能观察启动链。实验不测硬件虚拟化性能，也不据仿真耗时推算生产性能。

## 准备一个小型根文件系统

在 Linux x86-64 上准备 qemu-system-x86_64、cpio 和静态 busybox。静态程序运行时不需另带动态加载器和相应共享库。准备一个可信且普通用户可读的 x86-64 Linux 启动映像。可以从发行版的已验证内核包解出，避免更改正在运行的系统。以下给出 Debian 包格式的示例，`KERNEL_DEB` 应指向已下载的对应映像包。若已经有内核文件，只需设置 KERNEL。

```sh
dpkg-deb -x "$KERNEL_DEB" ./kernel-copy
ls ./kernel-copy/boot/
export KERNEL="$(find "$PWD/kernel-copy/boot" -name 'vmlinuz-*' -print -quit)"
export BUSYBOX=/bin/busybox
test -r "$KERNEL" && bash boot.sh
```

**[boot.sh](boot.sh)**

```bash
#!/usr/bin/env bash
set -euo pipefail
: "${KERNEL:?Point KERNEL at a readable x86-64 Linux bzImage}"
: "${BUSYBOX:=/bin/busybox}"
d="$(mktemp -d /tmp/qemu-book.XXXXXXXX)"
echo "Lab: $d"
mkdir -p "$d/root/"{bin,dev,proc,sys}
cp "$BUSYBOX" "$d/root/bin/busybox"
cp init "$d/root/init"
chmod +x "$d/root/init"
printf '%s\n' 'hello from the initramfs' >"$d/root/lesson.txt"
(cd "$d/root" && find . -print0 | cpio --null -o -H newc --quiet) >"$d/ram.cpio"
qemu-system-x86_64 -accel tcg -cpu max -m 384M -smp 1 \
  -kernel "$KERNEL" -initrd "$d/ram.cpio" \
  -append "console=ttyS0 rdinit=/init quiet panic=1" \
  -nographic -monitor none -nic none -no-reboot
```

**[init](init)**

```
#!/bin/busybox sh
/bin/busybox --install -s /bin
export PATH=/bin
mount -t proc proc /proc
mount -t sysfs sysfs /sys
hostname guest-book
echo "guest name=$(hostname) kernel=$(uname -r) init=$$"
grep '^MemTotal:' /proc/meminfo
echo "guest message: $(cat /lesson.txt)"
poweroff -f
```

`cpio` 把文件树装进 newc 归档。内核解包 initramfs，按 `rdinit=/init` 执行本章脚本。`console=ttyS0` 与终端输出对应。脚本中的挂载、主机名和关机操作仅在来宾初始化时执行。**只运行 boot.sh，切勿在宿主直接执行 init 文件。**

## 用输出验收

实测 `guest name=guest-book kernel=6.8.0-155-generic init=1`，读取 lesson.txt 后输出关机提示。MemTotal 小于所分配的 384 MiB，因为有内核和保留区使用的内存。把 `-m 384M` 改成 512M 后重复启动，记录 MemTotal 差值。修改 lesson.txt 的生成内容后再启动，验证是重新打包的文件进入了来宾。

**排错**　找不到 /init 时检查可执行位、文件换行、解释器路径和 BusyBox 是否静态链接。没有控制台输出时核对串口参数。内核架构不匹配时回到发行包核对架构。脚本只创建自己的临时目录，启动过程不挂接宿主原有磁盘。

[QEMU 系统仿真与加速](https://www.qemu.org/docs/master/system/introduction.html) · [直接启动 Linux](https://www.qemu.org/docs/master/system/linuxboot.html) · [initramfs](https://docs.kernel.org/filesystems/ramfs-rootfs-initramfs.html)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-c0202"></a>

### 虚拟机（Virtual Machine / VM）

把来宾内存换成 384M，再让 init 打印当前 PID、内核版本和机器名。哪些信息属于来宾？

<details>
<summary>核对做法与结果</summary>

跟踪虚拟 CPU 与内存、来宾内核、初始文件系统和用户态 init。控制台应看见 PID 1 和来宾机器名。实际可用内存小于配置上限，不能从一个主机进程的常驻内存直接推断来宾可用量。

[回看讲解](#learn-c0202)

</details>

<a id="try-c0203"></a>

### Hypervisor（虚拟机监控程序）

标出 QEMU 实验中指令执行、虚拟设备、内核和用户进程分别由哪一层提供。怎样证明用了硬件加速？

<details>
<summary>核对做法与结果</summary>

核对启动参数和可用加速器。本例 TCG 是软件翻译与仿真路径，设备模型由 QEMU 提供，来宾运行自己的内核。能成功启动不能证明使用了 KVM 或其他硬件辅助。

[回看讲解](#learn-c0203)

</details>

---

[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-01)　·　[下一章 →](../02-docker/README.md)
