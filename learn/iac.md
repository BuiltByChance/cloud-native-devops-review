# 基础设施即代码，从「请再开一份」改成可检查的变更

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/05-iac/README.md)　·　[独立练习](../practice/05-iac/README.md#try-c0501)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Bash 引号、变量、管道和参数](basics/bash.md)

**需要时回看**　[声明式管理](declarative.md)

周五把书目服务从两份加到三份。周一同事发现后台显示两份，应用配置写三份，聊天记录说「多开一份」。如果现在重装一遍，该开几份？怎样知道周五改了什么？

**基础设施**包括让应用运行所需的机器、网络、存储、权限等。**基础设施即代码**（Infrastructure as Code，缩写 IaC）把这些资源的定义或创建过程写进可由工具读懂的文件。文件可以保留修改历史、接受检查，再由工具执行。与手工操作相比，多出来的价值是能追查、比较和重复。

## 用纸先做一遍

把工作拆成下表。这里只讨论数量，不考虑资源身份、依赖关系与更新方式，下一篇再看真实工具。

| 时刻 | 写下的目标 | 实际有几份 | 现在的计划 |
| --- | ---: | ---: | --- |
| 周五上午 | 2 | 2 | 无需操作 |
| 修改并保存 | 3 | 2 | 增加 1 份 |
| 执行成功后 | 3 | 3 | 无需操作 |
| 有人手工关掉一份 | 3 | 2 | 再补 1 份 |

最后一行出现了**漂移**，实际情况偏离了预期。还需要有人或系统去读取当前状态、比较并行动。只保存配置文件不会让机器自行改变。

## 写出最小差异算法

新建 `diff.py`，用 `python diff.py` 运行。

```python
def plan(want, have):
    gap = want - have
    if gap > 0:
        return "add", gap
    if gap < 0:
        return "remove", -gap
    return "keep", 0

for actual in [2, 3, 4]:
    print(actual, plan(3, actual))
```

`want` 是想要的数量，`have` 是观察到的数量。括号里的两个参数按位置接收值。`return "add", gap` 一次交回两个值，打印时外面有一对圆括号，称为元组。数量多了时差为负，例如 `3 - 4` 得 −1，取相反数 `-gap` 得到要减的份数 1。

依次输出 `2 ('add', 1)`、`3 ('keep', 0)`、`4 ('remove', 1)`。程序只在屏幕打印，它不持有管理资源的权限。把 `plan(3, actual)` 换成 `plan(2, actual)`，先预测最后一行会怎样变。

## 两个工具为什么要交接

配套实作用一份 `main.tf` 定义目标数据，再从 Terraform 导出 `desired.json`。Ansible 用这份数据生成应用要读的 `shelf.properties`。在这条路径里，Terraform 只记住内置练习对象，Ansible 只管文件。最后想让 Kubernetes 真正扩容，还得另外给它提交副本目标并观察就绪状态。

如果发现应用仍显示 2，沿着数据往前看。目标文件是否真的变成了 3？导出的 JSON 是新的吗？生成文件的步骤执行了吗？应用重新加载过文件吗？逐份核对比反复点「执行」更能定位问题。

<details>
<summary>练习　脚本每跑一次都把当前数量加 1。第一次成功但网络断开，重跑有什么风险？</summary>

第一次从 2 变成 3，再执行就会变成 4。若目标始终写 3，每次先重新读实际状态再比较，第二次理想情况下会得到 keep。相同输入重复执行仍保持同一目标状态叫幂等。实际系统还应处理并发操作和读到旧数据的可能性。

</details>

---

**继续动手**　[Terraform 计划一次变更，Ansible 把它写成应用配置](../practice/05-iac/README.md)　·　[独立完成一道变式](../practice/05-iac/README.md#try-c0501)

**原始资料**　[developer.hashicorp.com](https://developer.hashicorp.com/terraform/intro)

[← Kubernetes](kubernetes.md)　·　[专题目录](README.md)　·　[Terraform →](terraform.md)
