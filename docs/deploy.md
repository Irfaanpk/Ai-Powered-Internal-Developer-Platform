# From a service request to a running pod

[Overview](../README.md) · [Incident lab](incident.md)

Use an isolated cluster with a fresh idp-demo namespace managed by this project. You need kubectl, Terraform, Helm 3 and a context in ~/.kube/config. The GitOps path assumes Argo CD in argocd and Kyverno already installed. Keep credentials and Terraform state outside version control.

## 1. Preview the request

In a Backstage installation with the scaffolder and GitHub integration, import the [template](../backstage/template.yaml) using its GitHub file URL. Allow Template entities in the catalog. Replace the example owner with an existing team. In the template editor dry run, select platform-web and a replica count. Inspect the generated catalog-info.yaml and values.yaml. The template does not publish anything. For this single-service demo, submit the reviewed replica count as a PR to chart/values.yaml. A different service name needs its own Argo CD application.

## 2. Prepare the namespace

~~~bash
kubectl config current-context
export TF_VAR_context="$(kubectl config current-context)"
terraform -chdir=infra init
terraform -chdir=infra plan
terraform -chdir=infra apply
kubectl -n idp-demo get resourcequota
~~~

Confirm the context is the disposable cluster before accepting the plan. The quota allows eight pods, one CPU of requests and 1 GiB of memory requests.

## 3. Review the chart and admission policy

~~~bash
helm lint chart
helm template platform-web chart --namespace idp-demo > rendered.yaml
kubectl apply -f policy/non-root.yaml
kubectl -n idp-demo apply --dry-run=server -f rendered.yaml
~~~

Verify Kyverno is ready before testing. The policy checks regular containers for an explicit non-root setting. Confirm a server-side dry run of a test pod without that setting is rejected by the named policy. Check the Trivy report for the exact image before deployment. For a real release, review the image digest and use an immutable reference.

## 4. Choose one deployment owner

**Argo CD** — Review the source repository and destination, then apply the application and sync platform-web in the Argo CD UI. Use a restricted AppProject for shared clusters.

~~~bash
kubectl apply -f gitops/application.yaml
~~~

**Standalone Helm** — If you skipped Argo CD, install directly instead.

~~~bash
helm upgrade --install platform-web chart -n idp-demo --wait --timeout 3m
~~~

## 5. Verify and roll back

~~~bash
kubectl -n idp-demo rollout status deployment/platform-web --timeout=180s
kubectl -n idp-demo get pods -l app=platform-web
kubectl -n idp-demo port-forward svc/platform-web 18080:80
~~~

In another shell, run `curl -f http://127.0.0.1:18080/`. Expect HTTP 200. Stop forwarding with Ctrl+C. For GitOps, revert the release commit and sync. For Helm, inspect release history and roll back to the last verified revision.

## Cleanup

For Argo CD, remove the application and its managed resources using cascading deletion in the UI. For Helm, run `helm uninstall platform-web -n idp-demo`. Delete the lab policy with `kubectl delete -f policy/non-root.yaml`. Verify the namespace contains no unrelated workloads before running `terraform -chdir=infra destroy` with the original state and context. Namespace removal deletes remaining namespaced resources.
