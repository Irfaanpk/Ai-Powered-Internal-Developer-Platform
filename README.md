# AI-Powered Internal Developer Platform with GitOps & DevSecOps

A developer requests a web service, a reviewer checks the proposed change, and an operator syncs the approved release to Kubernetes. If a pod fails, the triage tool turns diagnostic findings into a short review request.

[Run the incident lab](#run-the-incident-lab) · [Deploy a test service](docs/deploy.md) · [Try AI analysis](docs/incident.md) · [Architecture gallery](assets/)

## Run the incident lab

Python 3.10+ is enough for the offline path. No cluster, model or cloud account is required.

~~~bash
git clone https://github.com/Irfaanpk/Ai-Powered-Internal-Developer-Platform.git
cd Ai-Powered-Internal-Developer-Platform
python3 lab/triage.py lab/example.json
python3 -m unittest discover -s lab -v
~~~

The fixture represents a pod that cannot pull its image. The default run uses deterministic rules and produces this result.

~~~json
{
  "mode": "offline-rules",
  "status": "REVIEW_REQUIRED",
  "advice": "Verify the image tag exists and check registry access for the workload."
}
~~~

The optional [LangGraph workflow](docs/incident.md) sends diagnostic text to a local Ollama model. Neither path has a deployment tool. A person reviews the evidence before proposing a change in Git.

## Architecture

~~~mermaid
flowchart TB
  B["Backstage template"] -->|Preview| R["Developer prepares a PR"]
  R --> C["GitHub Actions • tests, lint and Trivy"]
  C --> M["Reviewer merges to main"]
  M --> A["Argo CD • manual sync"]
  T["Terraform • namespace and quota"] --> K["Kubernetes • idp-demo"]
  A -->|Helm chart| K
  K -->|Export findings| F["K8sGPT report"]
  F --> L["Rules or LangGraph + Ollama"]
  L --> H["Operator reviews advice"]
  H -->|Propose a fix| R
~~~

## Repository guide

| Area | Included | Boundary |
|---|---|---|
| [Self-service](backstage/template.yaml) | Backstage template for catalog metadata and replica count | Preview only. A developer submits the change. |
| [Infrastructure](infra/main.tf) | Terraform namespace and resource quota | Requires an existing Kubernetes cluster |
| [Delivery](chart/) | Helm deployment and internal HTTP service | No public ingress |
| [GitOps](gitops/application.yaml) | Argo CD tracks the chart on main | Manual sync |
| [Security](policy/non-root.yaml) | Namespace-scoped Kyverno rule and CI image scan | Trivy reports findings without blocking merges |
| [Triage](lab/triage.py) | K8sGPT-style JSON input and optional local inference | Advisory output only |
| [Observability](docs/incident.md#observability-plan) | Prometheus, Grafana and Loki queries | Integration plan for an existing stack |

## Try a release change

Change the replica count in [chart/values.yaml](chart/values.yaml) from 2 to 3 on a branch. Review the [workflow](.github/workflows/checks.yml) results and the rendered manifest before merging. In a configured lab, sync the Argo CD application and verify three ready replicas. Revert the commit and sync again to restore the previous state.

## Verification scope

The offline test suite covers a failed image pull, a clean report, invalid input, untrusted diagnostic text and a simulated model response. Live model inference, cluster admission and end-to-end delivery require the separate lab setup. No production rollout or performance results are claimed.
