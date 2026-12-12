"""仅在内存中演示副本数量、可调度容量和就绪条件之间的区别。"""

from dataclasses import dataclass, field
from typing import Dict, Optional


@dataclass
class Pod:
    assigned_at: Optional[int] = None
    ready: bool = False


@dataclass
class Model:
    pods: Dict[str, Pod] = field(default_factory=dict)
    next_id: int = 1

    def reconcile(self, target):
        """只按受管 Pod 的数量增减对象，不在此处判断就绪。"""
        changes = []
        while len(self.pods) < target:
            name = f"p{self.next_id}"
            self.next_id += 1
            self.pods[name] = Pod()
            changes.append("+" + name)
        while len(self.pods) > target:
            # 为了使演示可复现，固定先删最后创建的对象。
            name, _ = self.pods.popitem()
            changes.append("-" + name)
        return ",".join(changes) or "-"

    def schedule(self, tick, capacity):
        """每个 Pod 占一份等量资源。已分配的 Pod 即使未就绪也占容量。"""
        used = sum(p.assigned_at is not None for p in self.pods.values())
        for pod in self.pods.values():
            if used >= capacity:
                break
            if pod.assigned_at is None:
                pod.assigned_at = tick
                used += 1

    def probe(self, tick, unhealthy):
        """分配后的下一轮才可能就绪，指定的 Pod 本轮探测失败。"""
        for name, pod in self.pods.items():
            pod.ready = (
                pod.assigned_at is not None
                and pod.assigned_at < tick
                and name != unhealthy
            )

    def groups(self):
        waiting, warming, ready = [], [], []
        for name, pod in self.pods.items():
            if pod.assigned_at is None:
                waiting.append(name)
            elif pod.ready:
                ready.append(name)
            else:
                warming.append(name)
        return tuple(",".join(names) or "-" for names in (waiting, warming, ready))


def main():
    model = Model()
    # 期望数、总容量、本轮就绪检查失败的对象、外部删除的对象。
    scenario = [
        (3, 2, None, None),
        (3, 2, None, None),
        (3, 2, "p1", None),
        (3, 3, None, None),
        (3, 3, None, None),
        (3, 3, None, "p2"),
        (3, 3, None, None),
        (2, 3, None, None),
        (2, 3, None, None),
    ]
    # 逐轮核对控制器动作和三个互斥集合，避免只检查最终副本数。
    expected = [
        ("+p1,+p2,+p3", "p3", "p1,p2", "-"),
        ("-", "p3", "-", "p1,p2"),
        ("-", "p3", "p1", "p2"),
        ("-", "-", "p3", "p1,p2"),
        ("-", "-", "-", "p1,p2,p3"),
        ("+p4", "-", "p4", "p1,p3"),
        ("-", "-", "-", "p1,p3,p4"),
        ("-p4", "-", "-", "p1,p3"),
        ("-", "-", "-", "p1,p3"),
    ]
    observed = []
    print("tick goal cap  change       waiting  not-ready  ready")
    for tick, (target, capacity, unhealthy, deleted) in enumerate(scenario, 1):
        if deleted is not None:
            del model.pods[deleted]
        change = model.reconcile(target)
        model.schedule(tick, capacity)
        model.probe(tick, unhealthy)
        waiting, not_ready, ready = model.groups()
        observed.append((change, waiting, not_ready, ready))
        print(f"{tick:4} {target:4} {capacity:3}  {change:12} "
              f"{waiting:8} {not_ready:10} {ready}")
    if observed != expected:
        raise AssertionError("observed states differ from the expected trace")
    print("PASS")


if __name__ == "__main__":
    main()
