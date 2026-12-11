import copy
import os
import sys
import unittest

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import check_cronjob  # noqa: E402

CRON_PATH = os.path.join(os.path.dirname(__file__), "..", "manifests", "cronjob.yaml")


def load_cronjob():
    with open(CRON_PATH, encoding="utf-8") as handle:
        return yaml.safe_load(handle)


class CheckCronJobTest(unittest.TestCase):
    def setUp(self):
        self.cron = load_cronjob()

    def mutated(self, mutate):
        cron = copy.deepcopy(self.cron)
        mutate(cron)
        return check_cronjob.check_cronjob(cron)

    def test_shipped_manifest_is_clean(self):
        self.assertEqual(check_cronjob.check_cronjob(self.cron), [])

    def test_default_concurrency_is_rejected(self):
        problems = self.mutated(lambda c: c["spec"].pop("concurrencyPolicy"))
        self.assertEqual(len(problems), 1)
        self.assertIn("concurrencyPolicy", problems[0])

    def test_replace_is_accepted(self):
        problems = self.mutated(
            lambda c: c["spec"].update(concurrencyPolicy="Replace")
        )
        self.assertEqual(problems, [])

    def test_missing_time_zone(self):
        problems = self.mutated(lambda c: c["spec"].pop("timeZone"))
        self.assertIn("timeZone", problems[0])

    def test_missing_starting_deadline(self):
        problems = self.mutated(lambda c: c["spec"].pop("startingDeadlineSeconds"))
        self.assertIn("startingDeadlineSeconds", problems[0])

    def test_history_too_long(self):
        problems = self.mutated(
            lambda c: c["spec"].update(
                successfulJobsHistoryLimit=10, failedJobsHistoryLimit=10
            )
        )
        self.assertEqual(len(problems), 2)

    def test_missing_run_deadline(self):
        problems = self.mutated(
            lambda c: c["spec"]["jobTemplate"]["spec"].pop("activeDeadlineSeconds")
        )
        self.assertIn("activeDeadlineSeconds", problems[0])

    def test_missing_ttl(self):
        problems = self.mutated(
            lambda c: c["spec"]["jobTemplate"]["spec"].pop("ttlSecondsAfterFinished")
        )
        self.assertIn("ttlSecondsAfterFinished", problems[0])


if __name__ == "__main__":
    unittest.main()
