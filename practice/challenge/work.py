def gate(doc):
    expected = doc["spec"]["replicas"]
    state = doc.get("status", {})
    if state.get("availableReplicas", 0) >= expected:
        return "PASS"
    return "WAIT"
