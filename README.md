![](./docs/banner.png)


# pmh-only/lab

<img src="./docs/flashlight.svg" width="90px" align="right"/>

This repository holds the Kubernetes configuration for my homelab, which serves
[pmh.codes](https://pmh.codes), [pmh.so](https://pmh.so), and their subdomains.

Argo CD watches [`apps/`](apps/) for application definitions. Each application
points to its manifests or Helm chart, following the
[app-of-apps pattern](https://argo-cd.readthedocs.io/en/stable/operator-manual/cluster-bootstrapping/#app-of-apps-pattern-alternative).
Image Updater tracks selected container images and commits updates back to Git.

## Contents

* Public DNS and private resolution: Technitium DNS Server
* HTTP routing and rewrites: the custom gateway and Envoy Gateway
* TLS certificates: cert-manager
* Static sites: RustFS
* Databases: MySQL, PostgreSQL, MongoDB, and Redis
* Monitoring: Grafana, Prometheus, and Thanos
* Tailscale gateway and internal connector
* Secrets: HashiCorp Vault and Vault Secrets Operator
* Volume and cluster backups: Velero and Kopia

## Sync Status
<!-- SYNC_TABLE_START -->

<table>
  
  <tr>
  <td><img src="https://argo.pmh.codes/api/badge?name=apps&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=argocd-access&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=as218822&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=authentik&revision=false&showAppName=true" width="200px" /><br /></td>
  </tr>
  
  <tr>
  <td><img src="https://argo.pmh.codes/api/badge?name=books&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=cap&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=cert-manager&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=cert-manager-technitium-webhook&revision=false&showAppName=true" width="200px" /><br /></td>
  </tr>
  
  <tr>
  <td><img src="https://argo.pmh.codes/api/badge?name=chatsolution&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=connect&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=database&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=descheduler&revision=false&showAppName=true" width="200px" /><br /></td>
  </tr>
  
  <tr>
  <td><img src="https://argo.pmh.codes/api/badge?name=dev&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=envoy-gateway&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=gateway&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=go&revision=false&showAppName=true" width="200px" /><br /></td>
  </tr>
  
  <tr>
  <td><img src="https://argo.pmh.codes/api/badge?name=guessaiword&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=heartbeat&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=here&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=image-updater&revision=false&showAppName=true" width="200px" /><br /></td>
  </tr>
  
  <tr>
  <td><img src="https://argo.pmh.codes/api/badge?name=immich&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=indexgen&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=keepy&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=keysboard&revision=false&showAppName=true" width="200px" /><br /></td>
  </tr>
  
  <tr>
  <td><img src="https://argo.pmh.codes/api/badge?name=kopia&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=mail&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=minecraft&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=minio&revision=false&showAppName=true" width="200px" /><br /></td>
  </tr>
  
  <tr>
  <td><img src="https://argo.pmh.codes/api/badge?name=monitoring&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=nameserver&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=notaikr&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=office&revision=false&showAppName=true" width="200px" /><br /></td>
  </tr>
  
  <tr>
  <td><img src="https://argo.pmh.codes/api/badge?name=otp&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=pdf&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=reloader&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=seafile&revision=false&showAppName=true" width="200px" /><br /></td>
  </tr>
  
  <tr>
  <td><img src="https://argo.pmh.codes/api/badge?name=solver&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=speed&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=spotify&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=stmt&revision=false&showAppName=true" width="200px" /><br /></td>
  </tr>
  
  <tr>
  <td><img src="https://argo.pmh.codes/api/badge?name=tailscale&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=thepool&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=trace&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=track&revision=false&showAppName=true" width="200px" /><br /></td>
  </tr>
  
  <tr>
  <td><img src="https://argo.pmh.codes/api/badge?name=traffic&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=vault&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=vault-secrets-operator&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=velero&revision=false&showAppName=true" width="200px" /><br /></td>
  </tr>
  
  <tr>
  <td><img src="https://argo.pmh.codes/api/badge?name=velero-ui&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
  
  <td><img src="https://argo.pmh.codes/api/badge?name=visualized&revision=false&showAppName=true" width="200px" /><br /></td>
  
  
</table>

<!-- SYNC_TABLE_END -->
    
    

## Rights
&copy; 2024-2026. Minhyeok Park <pmh_only@pmh.codes>. MIT Licensed.

Some of the configuration came from my previous repository, [pmh-only/composes](https://github.com/pmh-only/composes).
