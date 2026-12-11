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
