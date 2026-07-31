import tempfile
import unittest
from pathlib import Path

import schedule

from scheduler import NewsScheduler


class FakeAgent:
    def __init__(self):
        self.calls = []

    def publish_simple_news(self, **kwargs):
        self.calls.append(kwargs)
        return {"id": 1}


class NewsSchedulerTests(unittest.TestCase):
    def test_one_time_job_cancels_itself_and_defaults_to_draft(self):
        agent = FakeAgent()
        scheduler = NewsScheduler(agent=agent)
        with tempfile.TemporaryDirectory() as temporary_dir:
            scheduler.rss.state_file = Path(temporary_dir) / "rss.json"
            job = scheduler.schedule_simple_post(
                "09:00", "Post", "Conteúdo", repeat=False
            )
            result = job.job_func()

        self.assertIs(schedule.CancelJob, result)
        self.assertEqual("draft", agent.calls[0]["status"])

    def test_scheduler_instances_are_isolated(self):
        first = NewsScheduler(agent=FakeAgent())
        second = NewsScheduler(agent=FakeAgent())
        first.schedule_every_interval(1, "hours", lambda: None)
        self.assertEqual(1, len(first.get_scheduled_jobs()))
        self.assertEqual(0, len(second.get_scheduled_jobs()))


if __name__ == "__main__":
    unittest.main()
