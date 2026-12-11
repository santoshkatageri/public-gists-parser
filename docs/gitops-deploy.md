# Deploy to havcon-dev (GitOps)

GitHub-hosted runners cannot reach the kind cluster on the Mac, so nothing pushes to it.
The cluster pulls instead:

1. A push to `main` runs tests and publishes `ghcr.io/santoshkatageri/public-gists-parser:sha-<short>`.
2. The `bump-manifest` job commits that tag into `k8s/kustomization.yaml` (`[skip ci]`).
3. Argo CD in the cluster watches `k8s/` on `main` and syncs the change.
4. Kubernetes pulls the image from GHCR.

## One-time setup

Install Argo CD and the Application:

    export KUBECONFIG=~/.kube/havcon-dev.yaml
    kubectl create namespace argocd
    kubectl apply -n argocd --server-side -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
    kubectl apply -f argocd/application.yaml

The GHCR package must be public (Packages, `public-gists-parser`, Package settings, Change visibility),
or the cluster needs an imagePullSecret.

## Verify

    kubectl -n argocd get application gist-api
    kubectl -n gist-api get pods
    kubectl -n gist-api port-forward svc/gist-api 8080:80 &
    curl http://localhost:8080/_health

Argo CD polls every 3 minutes by default.
