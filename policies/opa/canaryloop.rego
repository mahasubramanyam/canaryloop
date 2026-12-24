package canaryloop.release

# OPA/Conftest policy (alternative to Kyverno): validates a rendered manifest
# set before promotion. Run locally: conftest test k8s/base -p policies/opa
# Deny any Pod/Rollout container that is privileged, root, or unbounded.

deny[msg] {
    some pod in input
    pod.kind == "Pod"
    container := pod.spec.containers[_]
    container.securityContext.privileged == true
    msg := sprintf("Pod %v container %v is privileged", [pod.metadata.name, container.name])
}

deny[msg] {
    some pod in input
    pod.kind == "Pod"
    container := pod.spec.containers[_]
    not container.securityContext.runAsNonRoot
    msg := sprintf("Pod %v container %v must set runAsNonRoot=true", [pod.metadata.name, container.name])
}

deny[msg] {
    some pod in input
    pod.kind == "Pod"
    container := pod.spec.containers[_]
    not container.resources.limits
    msg := sprintf("Pod %v container %v must set resource limits", [pod.metadata.name, container.name])
}

deny[msg] {
    some pod in input
    pod.kind == "Pod"
    container := pod.spec.containers[_]
    not startswith(container.image, "ghcr.io/canaryloop/")
    msg := sprintf("Pod %v uses unapproved image %v", [pod.metadata.name, container.image])
}
