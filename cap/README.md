# Cap

`https://cap.pmh.codes` serves Cap v4 and its dashboard. A dedicated, persistent
Valkey holds keys, sessions and widget assets; DuckDB holds analytics on a separate
PVC. Both images are digest-pinned and support the cluster's ARM64 nodes.

The sign-in page links to the internal, passkey, and Discord flows. Links stay on
the same origin and carry the HTML-escaped `next`/OIDC query. The internal flow
has no source buttons: `authentik/blueprints/cap.yaml` puts the password and
CAPTCHA on the same form. The server verifies the single-use CAPTCHA
**before checking the password**. An invalid password starts a new CAPTCHA, while an
invalid MFA code retries the MFA stage.

The Discord flow uses the Authentik source directly, without a password or
CAPTCHA. Authentik builds the OAuth URL, handles state, and returns users to
their application. The built-in identification stage also offers Discord sign-in.
`branding-css.yaml` applies `authentik/branding/theme.css` to the chooser using
the worker's ConfigMap-backed environment. The buttons are regular links.

`login-choice.yaml` removes the earlier selector objects. When upgrading from
that selector, use `authentik/migrate-pending-login-plans.py` to preview and clear
obsolete plans from unauthenticated sessions. The migration preserves
authenticated sessions and the return query. Test with a session created before
the upgrade to cover this path.

Authentik sends a JSON request to the internal Cap service to verify each solve.
Browsers load the self-hosted widget over public HTTPS, and a module served by
Authentik sets its dark theme and iframe size. The public CAPTCHA endpoints
must be reachable before login, or the sign-in flow would depend on itself.

## Passkey sign-in

Sign in with a local account at `https://auth.pmh.codes` and open **User
settings → Credentials → MFA Devices → Enroll → Passkey**. After enrolling,
choose **Continue with a passkey** on the sign-in screen and complete the Cap
CAPTCHA. The flow then prompts for a discoverable WebAuthn credential with
device user verification. Discord-linked accounts continue to sign in through
Discord so the guild check still runs.

## First deployment

Complete the Cap bootstrap **before publishing the authentik changes**. The
authentik worker deliberately requires its secret, rather than importing a stage
with an empty verification key. Keep an existing administrator session open when
enabling CAPTCHA.

1. Log in to Vault with permission to create the Cap policy/role and write the
   two KV paths below. Never commit credentials.

   ```sh
   export VAULT_ADDR=https://vault.pmh.codes
   vault login
   vault policy write cap - <<'EOF'
   path "secret/data/cap/cap-secrets" {
     capabilities = ["read"]
   }
   EOF
   vault write auth/kubernetes/role/cap \
     bound_service_account_names=vault-auth \
     bound_service_account_namespaces=cap \
     audience=vault token_policies=cap token_ttl=1h
   python -c 'import json,secrets; print(json.dumps({"ADMIN_KEY": secrets.token_hex(24)}))' \
     | vault kv put secret/cap/cap-secrets -
   ```

   Ensure the existing `authentik` Vault role's policy permits reading
   `secret/data/authentik/cap` (preserve its existing policies).

2. Commit/push **only** `apps/cap.yml` and `cap/` first. Let the existing app-of-apps
   create and synchronize Cap; do not use `kubectl apply` to deploy the workload.

3. Open the Cap dashboard and sign in using `ADMIN_KEY` from Vault. Under
   **Instance settings**:
   - **Visitor location / Your proxy or CDN**: use the custom header `X-Real-IP`.
     The edge nginx overwrites it with the visitor address. Envoy appends its
     preceding Kubernetes hop to `X-Forwarded-For`, and Cap reads the **last**
     entry of a configured forwarding header, so XFF would identify that
     `172.16.x.x` proxy instead of the visitor. The network policy restricts
     ingress to the trusted gateway and authentik namespaces. Keep the origin
     port private; never trust client-supplied forwarding headers directly.
   - **Widget files**: enable serving files from this server, using the versions
     bundled with the pinned image. Wait for the downloads to complete.
   - Create a site key named `authentik`, with allowed origin
     `https://auth.pmh.codes`. Copy its site key and secret.

4. Store the integration values in Vault. Set the two variables privately in
   your shell (do not paste secrets into tracked files or commands in shell
   history).

   ```sh
   read -r -p 'Cap site key: ' CAP_SITE_KEY
   read -r -s -p 'Cap secret key: ' CAP_SECRET_KEY
   export CAP_SITE_KEY CAP_SECRET_KEY
   python - <<'PY' | vault kv put secret/authentik/cap -
   import json, os
   key = os.environ["CAP_SITE_KEY"]
   print(json.dumps({
       "AUTHENTIK_CAP_ENDPOINT": f"https://cap.pmh.codes/{key}/",
       "AUTHENTIK_CAP_SECRET_KEY": os.environ["CAP_SECRET_KEY"],
       "AUTHENTIK_CAP_VERIFY_URL":
           f"http://cap-service.cap.svc.cluster.local:3000/{key}/siteverify",
   }))
   PY
   unset CAP_SITE_KEY CAP_SECRET_KEY
   ```

5. Check that `/health`, `/assets/widget.js` and `/assets/cap_wasm_bg.wasm`
   return HTTP 200 over public HTTPS. Then commit/push the `authentik/` changes.
   Vault Secrets Operator supplies the worker's environment; the mounted
   blueprint creates the stage and flow binding.

## Verification

```sh
kubectl get applications -n argocd cap authentik
kubectl get pods,pvc,httproute,vaultstaticsecret -n cap
kubectl get vaultstaticsecret authentik-cap -n authentik
kubectl rollout status deployment/authentik-worker -n authentik
curl --fail https://cap.pmh.codes/health
curl --fail --output /dev/null https://cap.pmh.codes/assets/widget.js
```

In a private browser window, confirm the login form presents password and Cap,
valid solves allow password verification, invalid tokens fail, and existing MFA
still runs. Invalid passwords must restart the flow with a new CAPTCHA; invalid
MFA codes must retry the MFA stage. A Cap outage must fail closed.
For passkeys, start from an application login in a fresh browser session and
confirm that Cap must be completed before the passkey prompt and that a
registered passkey returns you to the application.

`authentik/tests/cap-guard.py` checks the live blueprint, retry actions and server
verification order with mocked credentials. Run it using the command in its
docstring; it does not attempt passwords against real accounts or alter MFA data.

## Recovery and updates

- Preserve both PVCs and the Vault values. Losing Valkey loses site keys.
- Changing `ADMIN_KEY` makes encrypted site secrets unreadable; coordinate a
  Cap site-secret reset and Vault integration update instead of rotating it alone.
- Update image digests through Git review; do not silently follow `latest`.
- To disable CAPTCHA, set the identification stage's `captcha_stage` to `null`
  for internal sign-in or set the `cap-captcha` binding in the passkey flow to
  `state: absent` for passkey sign-in, then sync. Removing the blueprint file
  does not undo imported settings. For emergency recovery use `ak shell`
  through Kubernetes access and reconcile the same change in Git.
