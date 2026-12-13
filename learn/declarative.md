# 声明式管理，把「再开两个」改写为「最后要有两个」

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/03-kubernetes/README.md)　·　[独立练习](../practice/03-kubernetes/README.md#try-c0303)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Bash 引号、变量、管道和参数](basics/bash.md)

**需要时回看**　[容器编排](orchestration.md)

你和同事各收到一张同样的工单。上面写「再开两个实例」，两人各执行一次就可能变成四个。若工单写的是「总共要有两个」，第二个人会先检查已经有几个，够了就无需再开。声明式管理就是把期望的结果写清楚，让负责管理的系统计算需要采取的步骤。

## 用一个最小函数比较

新建 `desired.py` 并运行 `python desired.py`。

```python
def plan(desired, actual):
    diff = desired - actual
    if diff > 0:
        return "create", diff
    if diff < 0:
        return "remove", -diff
    return "keep", 0

for actual in [0, 1, 2, 3]:
    print(actual, plan(2, actual))
```

desired 表示目标，actual 表示实际。先算差。需要 2 个但只有 1 个，返回 create、1。有 3 个，差是 -1，负号再取反变成要移除的数量 1。恰好 2 时返回 keep、0。程序只是列出计划，没有实际创建或删除任何东西。

| 初始 | 要求每次「加 2」执行两次 | 两次都希望「总数为 2」，假设都已完成 |
| --- | ---: | ---: |
| 0 个 | 4 个 | 2 个 |
| 1 个 | 5 个 | 2 个 |

对同一输入重复应用，达到目标后不再额外改变结果，这个性质叫幂等。声明式管理常借助它实现可重复操作。若实际执行包含不可重复的副作用，光有一份写着目标的文件还不足以保证安全。

## 看懂一份声明的层级

打开配套 03-kubernetes 的 shelf.yaml。先读下面这个缩短的开头，它只用来定位字段，真正应用时使用完整文件。

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: shelf
spec:
  replicas: 2
  selector:
    matchLabels:
      app: shelf
```

`kind` 指要管理的对象种类，这里是管理应用版本与副本的 Deployment。`metadata.name` 给这一份对象取名字。`spec` 下面放期望配置，`replicas` 是目标副本数。`selector.matchLabels` 说明目标标签，完整文件里的 `spec.template.metadata.labels` 必须和选择条件匹配。

注意缩进。`replicas: 2` 里的 2 是整数，不能随手写成文字。spec 是对象当前应该是什么样，运行期间另有 status 报告观察到的结果。你改了硬盘上的文件，集群还没有读到它。需要把清单提交给正确的练习集群，控制器才会根据新目标工作。

## 文件、线上期望、现实可能同时不同

本地文件还是 2。有人在实验集群里临时把目标调成 3，目前只有两份就绪。此时本地目标 2、服务端保存的目标 3、就绪数量 2 都是真实值。直接再次提交旧文件可能把同事的临时调整改回去。协作时要明确由哪一份配置负责副本数，审查差异后再应用。

<details>
<summary>改写题　现有两个实例，怎样在文件里表示要三份？同一份文件提交三次会变成九份吗？</summary>

将完整 Deployment 的 `spec.replicas` 改为 3。仍是同一集群、命名空间、对象名且没有其他控制器改写目标时，重复应用仍期望三份。实际可能暂时少于三份，也可能因为滚动更新有额外实例。检查 status 和就绪数量再判断是否已经完成。

</details>

[Kubernetes 的声明式配置](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/declarative-config/)　·　[对象的 spec 与 status](https://kubernetes.io/docs/concepts/overview/working-with-objects/)

## 换个情况，自己判断

当前已有 1 个健康实例。连续两次提交同一份「期望总数 3」的声明，且每次都等到稳定。最终有几个？

- **A**　7 个
- **B**　3 个
- **C**　4 个

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 第一轮需要补 2 个。第二次看到当前值已经等于目标，无须再增加。

**如果你选了 A**　这相当于连续做了两遍加 3 的命令。相同的目标没有要求重复累加。

**如果你选了 C**　这是把首次声明误读成在现有数量上再加 3。声明描述最终总量。

</details>

---

**继续动手**　[Kubernetes 把两个副本接入 Service，再让一次发布卡在就绪探测](../practice/03-kubernetes/README.md)　·　[独立完成一道变式](../practice/03-kubernetes/README.md#try-c0303)

**原始资料**　[Kubernetes 文档](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/declarative-config/)

[← 容器编排](orchestration.md)　·　[专题目录](README.md)　·　[控制循环 →](control-loop.md)
