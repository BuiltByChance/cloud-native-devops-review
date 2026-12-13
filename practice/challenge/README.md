# 改错挑战 · 界面显示 2 个可用副本，为什么不能宣布发布完成

[专题首页](../../README.md)　·　[技术索引](../index.md)　·　[闭卷自测](../quiz.md)

**目标**　读懂 Deployment 状态快照，用观察代次、修订进度和可用数量共同判断是否放行。

**实测**　Python 3.13。已验证初始实现触发失败，参考实现通过同一套 6 项检查。

## 先复现失败

工作目录 `practice/challenge`。运行环境为 Python 3.10+ 标准库。初始文件特意保留了问题，第一次出现失败属于预期。只改 [work.py](work.py)，保留 [检查程序](check.py) 作为对照。

旧版本两个副本都能提供服务，新版刚创建一个副本但就绪检查失败。此时总可用数仍是 2。值班同学看见绿色数字就打算结束发布。检查程序给出与 `kubectl get deployment -o json` 同结构的裁剪样本，无需连接集群。

题目定义一条比较保守的练习用发布规则，只处理预期副本大于零、没有暂停的 Deployment。它只读快照，不会修改资源。真实交付还要验证服务实际返回的版本。

```sh
python check.py
```

修好后用 `python check.py --answer` 对照。Windows 也可用 `py -3` 代替 python。

## 写下预测后再改

1. 返回值可以是 WAIT、STOP 或 PASS。读取 `metadata.generation` 和 `status.observedGeneration`。控制器还没观察到这次修改时返回 WAIT，旧代次的成功和失败都不能当成新版结果。
2. 在当前代次，若条件中出现 `Progressing` 为字符串 `"False"` 且原因是 `ProgressDeadlineExceeded`，返回 STOP。其他情况只有总数、已更新、就绪及可用副本数均与目标一致才 PASS。
3. 其余全部 WAIT。不要把缺少状态字段的初始快照误当作已完成。说明为什么目标 2、总数 3、已更新 1、可用 2 尚需等待。

**[work.py](work.py)**

```python
def gate(doc):
    expected = doc["spec"]["replicas"]
    state = doc.get("status", {})
    if state.get("availableReplicas", 0) >= expected:
        return "PASS"
    return "WAIT"
```

## 对照答案

<details>
<summary>先尝试自己修好，再展开看原因和参考代码</summary>

观察代次决定这份状态能否用于当前变更。已更新副本数约束模板版本，总数检查旧副本是否仍计入，Ready 与 Available 分别体现就绪与满足可用条件。STOP 是这条练习规则要求停止放行并检查的信号，不能据此推断控制器已经回滚。PASS 也无法证明 Service 选择器、路由或应用数据正确。

**[answer.py](answer.py)**

```python
def gate(doc):
    expected = doc["spec"]["replicas"]
    state = doc.get("status", {})
    if state.get("observedGeneration") != doc["metadata"]["generation"]:
        return "WAIT"
    for item in state.get("conditions", []):
        if (item.get("type") == "Progressing"
                and item.get("status") == "False"
                and item.get("reason") == "ProgressDeadlineExceeded"):
            return "STOP"
    keys = ("replicas", "updatedReplicas", "readyReplicas", "availableReplicas")
    return "PASS" if all(state.get(k) == expected for k in keys) else "WAIT"
```

</details>

## 再加一条测试

从第三章保存一份去掉身份信息的实验快照，分别替换就绪数、可用数和观察代次。检查三种修改能否独立阻止放行。补一条服务级验收，用真实响应里的版本标志验证请求到了预期实例。

[Deployment 的进度和完成条件](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)　·　[Pod 状态](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)

**回到对应章节**　[02-docker](../02-docker/README.md)　·　[03-kubernetes](../03-kubernetes/README.md)　·　[05-iac](../05-iac/README.md)

---

**全部文件**　[answer.py](answer.py)　·　[check.py](check.py)　·　[work.py](work.py)

[专题首页](../../README.md)　·　[技术索引](../index.md)　·　[闭卷自测](../quiz.md)
