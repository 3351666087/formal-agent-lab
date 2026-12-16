"""Small open models on the school cluster: llama.cpp servers (one Tesla T4 each) plus an in-cluster runner.

Writes bench/k8s/local.yaml (a Deployment and a Service per model, and the runner Job) and
bench/local-models.json (what bench_run.py needs to call them). Weights are GGUF files on the PVC
isoflaw-models at /models/<name>.gguf, pushed there by bench/router_weights.sh.

  uv run --frozen python bench_local.py
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMAGE = "ghcr.nju.edu.cn/ggml-org/llama.cpp:server-cuda"
RUN_IMAGE = "docker.m.daocloud.io/library/python:3.13-slim"
# name: (total context, parallel slots, max_tokens per request)
SERVE = {
    "gemma-4-12b-it": (49152, 6, 6144),
    "gemma-4-e4b-it": (49152, 6, 6144),
    "ministral-3-8b": (49152, 6, 6144),
    "llama-3.1-8b": (65536, 8, 6144),
    "phi-4": (40960, 5, 6144),
    "granite-4.2-8b": (65536, 8, 6144),
    "olmo-3-7b": (24576, 4, 6144),  # 65536 failed: KV cache did not fit on a T4
    "r1-distill-qwen-7b": (65536, 4, 14000),
}


REPLICAS = {"gemma-4-12b-it": 4, "r1-distill-qwen-7b": 3, "gemma-4-e4b-it": 3}
# extra request fields. Granite 4.2's chat template turns thinking on by default; in that mode it ran into the
# 6,144-token cap on 34 of its first 78 answers (18 with no answer text at all), about 10 minutes each, so on
# 2026-12-02 it was switched to non-thinking, like the Qwen models. Those 78 answers are in bench/aside/.
EXTRA = {"granite-4.2-8b": {"chat_template_kwargs": {"enable_thinking": False}}}
# thinking models: answers count as done only with their thinking text stored (kept from 2026-12-02 on; earlier answers
# are run again, see bench_run.py need_reasoning)
THINKING = {"gemma-4-12b-it", "gemma-4-e4b-it", "r1-distill-qwen-7b"}
# long-context servers for redrawing answers cut off by the cap (bench_extend.py): slots, context per slot, the old cap,
# the new cap, draws per answer before giving up, and at most this many replicas (bench/cluster_run.py starts only as
# many as the model's cut-off answers can keep busy).
# Gemma 4 12B keeps full-length attention memory in only 8 of its 48 layers (one KV head of width 512, about 9 KB per
# token at q8_0), so 6 slots x 34,816 tokens need about 1.2 GB more than the main server: about 10 GB of the T4's 15;
# its new cap is 32,768, as for the Gemma 4 models on the Gemini API.
# Every other model (user, 2026-12-02: "所有模型被截断的都补跑吧") gets the same total context as its main server,
# which is known to fit on a T4 (Granite's main server uses 14.4 of the 15 GB), cut into slots of 32,768 tokens; the
# new cap leaves 1,536 tokens for the prompt (the longest prompt is 1,321 tokens, Ministral's). Phi-4 was trained on
# 16,384 tokens, so its slots are that long; OLMo 3's main server holds only 24,576 tokens (65,536 did not fit), so
# it gets one slot of that size.
LONG = {"gemma-4-12b-it": {"slots": 6, "slot_ctx": 34816, "max_tokens": 32768}}
for _n, (_c, _s, _m) in SERVE.items():
    if _n not in LONG:
        _slot = 16384 if _n == "phi-4" else min(32768, _c)
        LONG[_n] = {"slots": max(1, _c // _slot), "slot_ctx": _slot, "max_tokens": _slot - 1536}
for _n, _e in LONG.items():
    _e.update(cap=SERVE[_n][2], max_draws=8, replicas=12)
# models whose embedded chat template llama.cpp cannot parse: use a built-in template instead of --jinja
TEMPLATE = {"olmo-3-7b": ["--chat-template", "chatml"]}


def deployment(name, ctx, slots, k=None, replicas=None):
    k = k or name.replace(".", "-")
    tmpl = ", ".join(f'"{x}"' for x in TEMPLATE.get(name, ["--jinja"]))
    return f"""---
apiVersion: apps/v1
kind: Deployment
metadata: {{name: {k}, namespace: isoflaw, labels: {{app: {k}}}}}
spec:
  replicas: {REPLICAS.get(name, 1) if replicas is None else replicas}
  selector: {{matchLabels: {{app: {k}}}}}
  template:
    metadata: {{labels: {{app: {k}}}}}
    spec:
      initContainers:
      - name: wait-weights
        image: {IMAGE}
        command: ["sh", "-c", "until [ -f /models/{name}.gguf ]; do echo waiting; sleep 60; done"]
        volumeMounts: [{{name: models, mountPath: /models}}]
      containers:
      - name: server
        image: {IMAGE}
        args: ["--host", "0.0.0.0", "--port", "8080", "-m", "/models/{name}.gguf", "--alias", "{name}", "-ngl", "99",
               "-c", "{ctx}", "-np", "{slots}", {tmpl}, "--flash-attn", "on", "--cache-type-k", "q8_0", "--cache-type-v", "q8_0"]
        env: [{{name: NVIDIA_VISIBLE_DEVICES, value: all}}]
        ports: [{{containerPort: 8080}}]
        readinessProbe: {{httpGet: {{path: /health, port: 8080}}, periodSeconds: 20, failureThreshold: 90}}
        resources: {{limits: {{nvidia.com/gpu: 1}}, requests: {{cpu: "4", memory: 16Gi}}}}
        volumeMounts: [{{name: models, mountPath: /models}}]
      volumes: [{{name: models, persistentVolumeClaim: {{claimName: isoflaw-models}}}}]
---
apiVersion: v1
kind: Service
metadata: {{name: {k}, namespace: isoflaw}}
spec:
  selector: {{app: {k}}}
  ports: [{{port: 8080, targetPort: 8080}}]
"""


RBAC = """---
apiVersion: v1
kind: ServiceAccount
metadata: {name: runner, namespace: isoflaw}
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata: {name: scale-models, namespace: isoflaw}
rules:
- {apiGroups: [apps], resources: [deployments/scale, deployments], verbs: [get, patch]}
- {apiGroups: [""], resources: [pods], verbs: [get, list]}
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata: {name: runner-scale, namespace: isoflaw}
subjects: [{kind: ServiceAccount, name: runner, namespace: isoflaw}]
roleRef: {apiGroup: rbac.authorization.k8s.io, kind: Role, name: scale-models}
"""
RUNNER = f"""---
apiVersion: batch/v1
kind: Job
metadata: {{name: runner, namespace: isoflaw}}
spec:
  backoffLimit: 20
  template:
    spec:
      serviceAccountName: runner
      restartPolicy: OnFailure
      containers:
      - name: runner
        image: {RUN_IMAGE}
        workingDir: /models/code
        command: ["sh", "-c", "mkdir -p logs && python -u bench/cluster_run.py >> logs/runner.log 2>&1"]
        env:
        - {{name: PIP_INDEX_URL, value: "http://devpi.cache.svc.cluster.local:3141/root/pypi/+simple/"}}
        - {{name: PIP_TRUSTED_HOST, value: devpi.cache.svc.cluster.local}}
        - {{name: ISOFLAW_ENV, value: /models/code/no-secrets.env}}
        resources: {{requests: {{cpu: "2", memory: 2Gi}}}}
        volumeMounts: [{{name: models, mountPath: /models}}]
      volumes: [{{name: models, persistentVolumeClaim: {{claimName: isoflaw-models}}}}]
"""


def main() -> int:
    (HERE / "bench" / "k8s").mkdir(parents=True, exist_ok=True)
    (HERE / "bench" / "k8s" / "local.yaml").write_text("".join(deployment(n, c, s) for n, (c, s, _) in SERVE.items()))
    (HERE / "bench" / "k8s" / "runner.yaml").write_text(RBAC + RUNNER)
    # slots per server; bench/cluster_run.py sets the worker count from slots and the live replica count
    cfg = {n: {"base_url": f"http://{n.replace('.', '-')}.isoflaw.svc.cluster.local:8080/v1", "served_model": n,
               "params": {"max_tokens": m, **EXTRA.get(n, {})}, "slots": s, "workers": 2 * s * REPLICAS.get(n, 1),
               "need_reasoning": n in THINKING}
           for n, (c, s, m) in SERVE.items()}
    (HERE / "bench" / "local-models.json").write_text(json.dumps(cfg, indent=1))
    # long-context servers start at zero replicas; bench/cluster_run.py scales them up after the model's main run
    (HERE / "bench" / "k8s" / "local-long.yaml").write_text("".join(
        deployment(n, e["slots"] * e["slot_ctx"], e["slots"], k=n.replace(".", "-") + "-long", replicas=0) for n, e in LONG.items()))
    ext = {n: {**e, "deploy": n.replace(".", "-") + "-long", "served_model": n,
               "base_url": f"http://{n.replace('.', '-')}-long.isoflaw.svc.cluster.local:8080/v1"} for n, e in LONG.items()}
    (HERE / "bench" / "local-extend.json").write_text(json.dumps(ext, indent=1))
    print("wrote bench/k8s/local.yaml, bench/k8s/runner.yaml, bench/local-models.json for", len(SERVE), "models")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
