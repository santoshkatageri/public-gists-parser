# Self-hosted runner for havcon-dev

The `deploy` job in `.github/workflows/ci-ghcr.yml` runs on a self-hosted runner
labelled `havcon-dev`, because GitHub-hosted runners cannot reach the Multipass
K3s cluster on the Mac. Build, test and the GHCR push still run on GitHub-hosted runners.

## Prerequisites on the Mac

- The havcon-dev cluster is up and `~/.kube/havcon-dev.yaml` exists.
- `kubectl` is installed: `KUBECONFIG=~/.kube/havcon-dev.yaml kubectl get nodes` works.
- The GHCR package is readable by the cluster (see below).

## Register the runner

1. Open <https://github.com/santoshkatageri/public-gists-parser/settings/actions/runners/new>
   and pick macOS and your CPU architecture (ARM64 on Apple Silicon).
2. Run the download and `./config.sh` commands it shows, with these answers:
   - Runner group: Default
   - Runner name: `havcon-dev-mac`
   - Additional labels: `havcon-dev`
   - Work folder: `_work`
3. Start it: `./run.sh` for a foreground test, or install it as a login service with
   `./svc.sh install && ./svc.sh start`.
4. The runner should show as Idle on the Runners page.

The registration token is short-lived and comes from that page. Do not commit it.

## Create the `havcon-dev` environment

Settings, Environments, New environment, `havcon-dev`. Optionally add yourself as a
required reviewer to gate each deploy.

## Image pull access

New GHCR packages are private by default. Either:

- Make the package public: Packages, `public-gists-parser`, Package settings, Change visibility. This is the simplest option; the image holds no secrets.
- Or keep it private and create a pull secret with a PAT that has `read:packages`, then add
  `imagePullSecrets: [{name: ghcr}]` to `k8s/deployment.yaml`:

      kubectl --kubeconfig ~/.kube/havcon-dev.yaml -n gist-api create secret docker-registry ghcr \
        --docker-server=ghcr.io --docker-username=<user> --docker-password=<PAT>

## Security

A self-hosted runner executes workflow code on your Mac. Keep the deploy job restricted to
pushes on `main` (it is), and under Settings, Actions, General set "Fork pull request
workflows" to require approval for all outside collaborators, so a fork PR cannot run on the runner.

## Verify

After a push to `main`:

    KUBECONFIG=~/.kube/havcon-dev.yaml kubectl -n gist-api get pods
    curl http://<node-ip>:30080/_health

`<node-ip>` comes from `multipass list`.

## Manual deploy

    export KUBECONFIG=~/.kube/havcon-dev.yaml
    kubectl apply -k k8s/
    kubectl -n gist-api set image deployment/gist-api gist-api=ghcr.io/santoshkatageri/public-gists-parser:sha-<short>
