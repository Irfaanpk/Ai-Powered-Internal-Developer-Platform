terraform {
  required_version = ">= 1.6.0"
  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.30"
    }
  }
}

variable "context" {
  type        = string
  description = "Name of a disposable Kubernetes context"
}

provider "kubernetes" {
  config_path    = pathexpand("~/.kube/config")
  config_context = var.context
}

resource "kubernetes_namespace_v1" "demo" {
  metadata {
    name = "idp-demo"
  }
}

resource "kubernetes_resource_quota_v1" "budget" {
  metadata {
    name      = "demo-budget"
    namespace = kubernetes_namespace_v1.demo.metadata[0].name
  }
  spec {
    hard = {
      "pods"            = "8"
      "requests.cpu"    = "1"
      "requests.memory" = "1Gi"
    }
  }
}
