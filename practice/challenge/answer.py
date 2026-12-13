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
