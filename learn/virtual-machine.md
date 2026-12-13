# 虚拟机开机时，究竟是哪一个系统在启动

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-vm/README.md)　·　[独立练习](../practice/01-vm/README.md#try-c0202)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[打开终端、进入目录、读命令、停止服务](basics/terminal.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[Bash 引号、变量、管道和参数](basics/bash.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

在现有电脑上学习另一个 Linux 系统，你希望它有自己的内核、进程编号和文件目录，试完可以单独关机。虚拟机给这个系统呈现一套虚拟硬件。这个系统照常启动自己的操作系统，把那套硬件当作所运行的机器。

运行虚拟化程序的这一边称为宿主，虚拟机里运行的系统叫来宾。内核是操作系统管理进程、内存和设备访问的核心程序。一个进程是正在执行的程序实例。来宾里的进程由来宾内核管理。下面的实验只启动一个极小的 Linux 来宾，读一条消息就结束。

## 先按开机顺序在纸上画四层

| 顺序 | 发生什么 | 本次实验给它的东西 |
| --- | --- | --- |
| 1 | 宿主启动一个系统仿真程序 | QEMU |
| 2 | 程序准备来宾可见的虚拟硬件 | 1 个虚拟 CPU、384 MiB 内存、串口 |
| 3 | 来宾 Linux 内核开始运行 | 本次选择的 Linux 启动映像 |
| 4 | 内核启动用户空间第一个进程 | 临时文件系统中的 /init |

来宾也可以拥有虚拟硬盘和网卡。为了看清启动链，本例没接入业务硬盘或外部网络。起初的文件来自一份放在内存里、随内核启动解开的文件归档，叫 initramfs。它里面有 /init 脚本、一个提供多种小工具的 BusyBox 和一份 lesson.txt。

## 先看输出，判断人在宿主还是来宾

配套 01-vm 的一次实际运行打印了以下几行。版本号和可用内存会随实验环境变化。

```text
guest name=guest-book kernel=6.8.0-155-generic init=1
MemTotal:         339192 kB
guest message: hello from the initramfs
```

- `guest-book` 是脚本在来宾里设置的主机名。终端仍是原来的窗口，内容来自虚拟串口，不能据此认为宿主也改名了。
- kernel 后是本次来宾的内核版本。即使数字恰好与宿主相同，来宾执行的是自己这一次启动的内核实例。
- init=1 代表来宾用户空间这个启动进程的 PID，也就是进程号。宿主上运行的 QEMU 是宿主另行管理的进程。
- 384 MiB 等于 393216 KiB。来宾报告的可管理内存还要扣除内核和保留区域等，所以 MemTotal 会小一些。它也不等于某个程序当前消耗的内存。

## 在自己的 Linux 实验环境启动

在配套 01-vm 里先打开 boot.sh 与 init 阅读。准备普通用户可读的 x86-64 Linux 内核映像、QEMU、cpio 和静态 BusyBox。实作给出了从已验证的发行包解出映像的方法。使用实作步骤设置 KERNEL 和 BUSYBOX，再在该文件夹运行 `bash boot.sh`。这是直接启动来宾内核的练习，不安装系统。

**只在宿主运行 boot.sh。不要在宿主直接执行 init。** 后者由来宾内核调用，包含来宾的挂载、主机名设置和关机动作。没有相应环境时先对照上面的实测输出，照着脚本做下面的分层练习。

```bash
d="$(mktemp -d /tmp/qemu-book.XXXXXXXX)"
echo "Lab: $d"
mkdir -p "$d/root/"{bin,dev,proc,sys}
cp "$BUSYBOX" "$d/root/bin/busybox"
cp init "$d/root/init"
```

这段是 boot.sh 的准备步骤。`$(...)` 接住命令输出的临时目录路径，d 保存它。echo 打印这个路径。大括号中的四个名字被 Bash 展开成四个路径。`mkdir -p` 一起创建所需目录，cp 把文件复制进临时目录。后续 `chmod +x` 让来宾能执行脚本，`find` 列出文件，管道将名单传给 cpio 打包。

再看脚本最后的 QEMU 命令。`-kernel` 选择内核，`-initrd` 交给内核启动归档，`rdinit=/init` 指定第一份用户程序。`console=ttyS0` 配合 `-nographic` 在当前终端看串口。最后由来宾请求关机，宿主终端重新出现提示符。

<details>
<summary>改写题　把 boot.sh 中生成 lesson.txt 的那句话改掉，却只在宿主改完就看不到来宾变化。还差什么？</summary>

运行中的来宾已经拿到了上一次打好的归档。要重新运行 boot.sh，让它创建新目录、重新打包并启动来宾。看第三行消息是否随之变化。再单独把分配的内存从 384M 调成 512M，观察 MemTotal 的变化，保持内核和其余选项不变。

</details>

[QEMU 直接启动 Linux](https://www.qemu.org/docs/master/system/linuxboot.html)　·　[Linux 初始根文件系统](https://docs.kernel.org/filesystems/ramfs-rootfs-initramfs.html)

## 换个情况，自己判断

想在现有电脑里启动一套有自己 Linux 内核的练习环境，关掉它时主系统继续工作。哪种安排直接符合要求？

- **A**　只为当前系统创建另一个登录账户
- **B**　在虚拟机里安装 Linux，启动来宾操作系统
- **C**　在同一个系统里再开一个终端窗口

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 来宾操作系统在虚拟硬件上启动自己的内核。正常关闭来宾可以保留宿主系统继续运行。

**如果你选了 A**　不同账户能拥有各自文件和设置，运行时仍然共用同一套系统内核。

**如果你选了 C**　终端是与程序交互的入口。新窗口没有启动另一套操作系统。

</details>

---

**继续动手**　[让一台最小虚拟机自己报告内核、内存和第一个进程](../practice/01-vm/README.md)　·　[独立完成一道变式](../practice/01-vm/README.md#try-c0202)

**原始资料**　[redhat.com](https://www.redhat.com/en/topics/virtualization/what-is-a-virtual-machine)

[专题目录](README.md)　·　[Hypervisor →](hypervisor.md)
