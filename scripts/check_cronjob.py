#!/usr/bin/env python3
"""Check the scheduling policy of CronJobs.

The API defaults allow overlapping runs, unbounded run time and a time zone
that follows the controller. Exit status is 1 if any CronJob fails a rule.
"""
import sys

import yaml

MAX_SUCCESS_HISTORY = 3
MAX_FAILED_HISTORY = 5


def check_cronjob(cron):
    """Return a list of problems for one CronJob document."""
    name = cron.get("metadata", {}).get("name", "<unnamed>")
    spec = cron.get("spec", {})
    job_spec = spec.get("jobTemplate", {}).get("spec", {})
    problems = []

    if spec.get("concurrencyPolicy", "Allow") == "Allow":
        problems.append(f"{name}: concurrencyPolicy must be Forbid or Replace")
    if "timeZone" not in spec:
        problems.append(f"{name}: timeZone is not set")
    if "startingDeadlineSeconds" not in spec:
        problems.append(f"{name}: startingDeadlineSeconds is not set")

    success = spec.get("successfulJobsHistoryLimit", 3)
    if success > MAX_SUCCESS_HISTORY:
        problems.append(
            f"{name}: successfulJobsHistoryLimit {success} exceeds {MAX_SUCCESS_HISTORY}"
        )
    failed = spec.get("failedJobsHistoryLimit", 1)
    if failed > MAX_FAILED_HISTORY:
        problems.append(
            f"{name}: failedJobsHistoryLimit {failed} exceeds {MAX_FAILED_HISTORY}"
        )

    if "activeDeadlineSeconds" not in job_spec:
        problems.append(f"{name}: jobTemplate activeDeadlineSeconds is not set")
    if "ttlSecondsAfterFinished" not in job_spec:
        problems.append(f"{name}: jobTemplate ttlSecondsAfterFinished is not set")
    return problems


def check_file(path):
    with open(path, encoding="utf-8") as handle:
        docs = list(yaml.safe_load_all(handle))
    problems = []
    for doc in docs:
        if doc and doc.get("kind") == "CronJob":
            problems.extend(f"{path}: {p}" for p in check_cronjob(doc))
    return problems


def main(paths):
    problems = [p for path in paths for p in check_file(path)]
    for problem in problems:
        print(problem, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
