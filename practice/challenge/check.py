"""Run in this directory using Python 3.10+."""
import sys
import unittest
if sys.argv[1:] == ["--answer"]:
    import answer as solution
elif sys.argv[1:]:
    raise SystemExit("Usage: python check.py [--answer]")
else:
    import work as solution


DEADLINE = {"type":"Progressing", "status":"False", "reason":"ProgressDeadlineExceeded"}


def document(**changes):
    status = dict(observedGeneration=12, replicas=2, updatedReplicas=2,
                  readyReplicas=2, availableReplicas=2)
    return dict(metadata={"generation":12}, spec={"replicas":2}, status={**status, **changes})


class Gate(unittest.TestCase):
    def test_complete(self):
        self.assertEqual(solution.gate(document()), "PASS")

    def test_not_observed(self):
        d = document(observedGeneration=11, conditions=[DEADLINE])
        self.assertEqual(solution.gate(d), "WAIT")
        del d["status"]
        self.assertEqual(solution.gate(d), "WAIT")

    def test_old_replicas_still_serve(self):
        d = document(replicas=3, updatedReplicas=1)
        self.assertEqual(solution.gate(d), "WAIT")

    def test_deadline(self):
        d = document(conditions=[{"type":"Available","status":"True"}, DEADLINE],
                     replicas=3, updatedReplicas=1)
        self.assertEqual(solution.gate(d), "STOP")

    def test_each_counter_matters(self):
        for key in ["readyReplicas", "availableReplicas", "updatedReplicas", "replicas"]:
            with self.subTest(key=key):
                self.assertEqual(solution.gate(document(**{key:1})), "WAIT")

    def test_desired_count_varies(self):
        d = document(readyReplicas=4, availableReplicas=4, updatedReplicas=4, replicas=4)
        d["spec"]["replicas"] = 4
        self.assertEqual(solution.gate(d), "PASS")


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]], verbosity=2)
