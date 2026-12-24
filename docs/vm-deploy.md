# VM delivery (Ansible, blueprint step 4a)

Rolling, serial deploy to legacy/edge VM targets — one host at a time:

```bash
ansible-playbook ansible/deploy-vm.yml \
  -i ansible/inventory/hosts.ini \
  -e image_ref=ghcr.io/canaryloop/canaryloop@sha256:<digest> \
  -e commit=<git-sha>
```

Per host the `deploy_service` role: creates `/opt/canaryloop`, drains traffic
(`MAINTENANCE` marker), pulls the digest-pinned image, renders `.env`
(mode `0600`) and the systemd unit, restarts via handlers, undrains, then
verifies `GET /healthz` with retries before moving to the next host.

- Inventory: `ansible/inventory/hosts.ini` (`[canaryloop_vms]`)
- Secrets: use Ansible Vault for anything sensitive — never plain group_vars.
- Local dry-run on one machine: add `localhost ansible_connection=local`
  under `[canaryloop_vms]` (the systemd/docker tasks still need Linux/Docker).
