# Review a failed image pull

[Overview](../README.md) · [Deployment guide](deploy.md)

## Optional AI workflow

Use a local Ollama instance listening on loopback with an installed model. Run from the repository root with Python 3.10 or later.

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r lab/requirements.txt
ollama list
python lab/triage.py lab/example.json --model llama3.2
~~~

Replace llama3.2 with a model from your local list. LangGraph runs three steps. It normalizes diagnostic entries, requests advice from the local model and sets review status independently of the response. A failed model call stops the run. No fallback response is presented as model output.

## Use real findings

In a disposable cluster, collect a namespace-limited report without AI explanation.

~~~bash
k8sgpt analyze --namespace idp-demo --output json > report.json
python3 lab/triage.py report.json
~~~

Inspect the report locally first. The parser accepts a results array with an error array per finding and Text or text strings. Compare your export with [the fixture](../lab/example.json) if your version differs. Remove sensitive values before enabling model mode. The model receives up to eight diagnostic strings of 400 characters each. Keep real reports out of Git.

## Human review

1. Compare pod events with the deployed image reference. Check the tag, registry access and last good release.
2. Treat model advice as untrusted. Discard recommendations that conflict with cluster evidence. A clean report is not a health guarantee.
3. If a fix is needed, submit a PR with the affected workload, evidence, change and rollback plan. Require branch review in GitHub if you need a technical approval gate. The script cannot enforce branch rules.
4. After review, sync the approved revision and verify ready pods plus the HTTP probe. Record the revision and outcome.

## Observability plan

These examples assume existing kube-state-metrics, Prometheus and Loki collectors. Adjust labels to match your environment.

| Question | Query |
|---|---|
| Which containers cannot pull images? | `kube_pod_container_status_waiting_reason{namespace="idp-demo",reason=~"ImagePullBackOff\|ErrImagePull"} == 1` |
| How many replicas are available? | `kube_deployment_status_replicas_available{namespace="idp-demo",deployment="platform-web"}` |
| What did the web pods log? | `{namespace="idp-demo",container="web"}` |

Use the first two queries in Grafana against Prometheus and the third against Loki. A container that never started may have no logs. Check Kubernetes events first.
