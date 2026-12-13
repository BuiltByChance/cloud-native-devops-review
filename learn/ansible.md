# Ansible 把三个值写进文件，为什么第二次没有改动

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/05-iac/README.md)　·　[独立练习](../practice/05-iac/README.md#try-c0503)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[打开终端、进入目录、读命令、停止服务](basics/terminal.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[Bash 引号、变量、管道和参数](basics/bash.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

**需要时回看**　[基础设施即代码](iac.md)　·　[Terraform](terraform.md)

目标是让应用拿到这样的三行文本。以前你可能手工打开文件改最后一个数字，现在要把这件事交给程序，并且保证重复执行不会多追加一行。

```text
app=shelf
port=8080
replicas=2
```

Ansible 由控制端读取一份按顺序执行的说明，叫 **playbook**。它先选定要操作的主机，再执行一个个任务（task）。完成「确保目录存在」「确保文件内容正确」这类具体工作的工具叫模块（module）。这次控制端和目标是同一台 Linux 练习机，不涉及登录其他机器。

## 先单独准备输入

准备一份完整实作 05-iac 的新副本，只在其目录内做实验。控制端需运行在支持的类 Unix 环境，Windows 读者可以使用自己的 Linux 练习环境。按[官方安装指南](https://docs.ansible.com/ansible/latest/installation_guide/intro_installation.html)准备 ansible-core，用 `ansible-playbook --version` 核对。

若已从完整 Terraform 工程导出 `desired.json`，先打开确认。也可以直接新建同名文件，内容如下，先把注意力放在写文件这一步。

```json
{"app_name":"shelf","app_port":8080,"app_copies":2}
```

JSON 里的字段名带双引号，8080 和 2 是数字。这里三个变量分别对应应用名、端口和副本数。短版 Terraform 例子少了端口，不能直接供这份 playbook 使用。

## 用缩进读 render.yaml

打开配套的 `render.yaml`。最上面的短横线开始一个列表项。`name` 给人看，`hosts: localhost` 选择本机，`connection: local` 要求直接在本机执行，`gather_facts: false` 跳过自动搜集系统信息。`vars` 下的 `playbook_dir` 表示这份说明所在的目录。

```yaml
vars:
  target: "{{ playbook_dir }}/lab-rendered"
```

这两行节选自完整文件。双花括号是模板语言 Jinja 的取值写法。假设文件位于 `/tmp/books`，替换后 target 就是 `/tmp/books/lab-rendered`。接下来跟着 `tasks` 读三个任务。

1. `ansible.builtin.assert` 检查必要条件。`app_copies | int >= 1` 先经过竖线右边的 int 过滤器转为整数，再比较大小。这里的竖线和 Bash 的管道属于不同语言。此处是基本检查，单独靠转换不能拒绝所有小数。上游 Terraform 还会检查整数条件。
2. `ansible.builtin.file` 设 `state: directory`，确保 target 这个目录存在。`mode: "0750"` 给所有者读写和进入权限，给同组读和进入权限，其他用户没有权限。引号保留权限值的写法。
3. `ansible.builtin.copy` 中的 `dest` 是目标文件名。`content: |` 这里的竖线又换了用途，在 YAML 指示保留后续缩进文本的换行。`replicas={{ app_copies }}` 会渲染成 `replicas=2`。文件权限 0640 表示所有者可读写、同组可读。

## 实际跑两遍

```bash
ansible-playbook -i localhost, -c local render.yaml -e @desired.json
cat lab-rendered/shelf.properties
ansible-playbook -i localhost, -c local render.yaml -e @desired.json
```

`-i` 指目标主机清单，`localhost,` 尾部的逗号告诉工具这是直接写出的列表。`-c local` 指本地连接，`-e` 增加变量，`@` 后给的是文件名。`cat` 读取落盘结果。

从空练习目录开始，第一次目录和文件发生变化，摘要里 `changed=2`。写文件任务中的 `notify` 在内容变化等引发 changed 时通知同名 **handler**。它一般在任务结束后执行。本例只打印提示，真实配置也可以触发服务重新加载。第二次输入相同，`changed=0`，提示也不再出现。这是对幂等性的一次实测。

## 预演变更再检查

把 JSON 里的 2 改为 3，执行下列命令。

```bash
ansible-playbook -i localhost, -c local render.yaml -e @desired.json --check --diff
cat lab-rendered/shelf.properties
```

`--check` 让支持预演的模块报告预计会发生的变化，`--diff` 显示变化内容。看到预报 `changed=1` 时，文件最后仍是 2。去掉两个预演参数重跑再读，才会看见 3。含秘密的文件不要把 diff 发到日志或公开仓库。

<details>
<summary>练习　只在练习文件末尾手动加一行 replicas=9，输入仍是 3。下一次执行会怎样？</summary>

copy 在这里管理整个文件，会恢复预期的三行，并通知 handler。再跑一次才回到 changed=0。若这份文件还有人手工维护的内容，需要提前划清谁管理哪一部分，整份覆盖会丢掉手工修改。

</details>

[Playbook](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_intro.html)　·　[预演与差异](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_checkmode.html)

## 换个情况，自己判断

Ansible 第一次把配置文件写成指定三行，第二次同样输入执行后显示 changed=0，文件内容正确。如何理解？

- **A**　changed=0 表示执行时发生了一个错误
- **B**　任务检查到已经符合目标，这次无须再改文件
- **C**　只要执行成功，每次都应该把三行再追加一遍

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 重复执行相同任务后状态稳定，体现了这一写入方式的幂等性。还可改一个输入再验证会有变化。

**如果你选了 A**　它统计发生改动的任务。失败情况需要另外查看 failed 等信息。

**如果你选了 C**　目标是文件恰好具有指定内容，持续追加会使第二次的结果不再符合要求。

</details>

---

**继续动手**　[Terraform 计划一次变更，Ansible 把它写成应用配置](../practice/05-iac/README.md)　·　[独立完成一道变式](../practice/05-iac/README.md#try-c0503)

**原始资料**　[docs.ansible.com · 1](https://docs.ansible.com/ansible/latest/getting_started/introduction.html)　·　[docs.ansible.com · 2](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html)

[← Terraform](terraform.md)　·　[专题目录](README.md)　·　[Serverless →](serverless.md)
