# devops-k8s-cronjob-safe-defaults

A hardened Kubernetes `CronJob` with the scheduling settings that are easy to
leave at their defaults and regret later: overlap policy, missed-run deadline,
run time limit, history retention and time zone.

## Why

Out of the box a `CronJob` allows overlapping runs, keeps three successful
and one failed job, and lets a stuck pod run forever. This example pins each of
those down and ships a small checker so the settings stay that way.

## Layout

- `manifests/` — namespace, service account, the CronJob
- `scripts/check_cronjob.py` — policy checker
- `tests/` — unit tests for the checker

## Settings worth setting

| Field | Value | Reason |
| --- | --- | --- |
| `concurrencyPolicy` | `Forbid` | a slow run never overlaps the next |
| `startingDeadlineSeconds` | `600` | a run that missed its window is skipped |
| `timeZone` | `Etc/UTC` | the schedule does not depend on the controller's zone |
| `activeDeadlineSeconds` | `3600` | a hung pod is killed before the next tick |
| `ttlSecondsAfterFinished` | `86400` | finished jobs and pods are cleaned up |
| history limits | `1` / `3` | enough to debug, little clutter |

The pod runs as a non-root user with a read-only root filesystem, all
capabilities dropped and no service account token.

## Validate

```sh
make validate
```

This runs `kubeconform -strict` against Kubernetes 1.33, the policy checker
and its unit tests. Needs `kubeconform`, Python 3 and PyYAML.
