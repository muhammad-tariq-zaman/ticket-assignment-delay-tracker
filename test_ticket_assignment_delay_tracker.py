import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unittest
from datetime import datetime
from main import delay_minutes, load_tickets, verdict


def ticket(created, assigned):
    return {"ticket_id": "T-1", "subject": "S",
            "created": datetime.strptime(created, "%Y-%m-%d %H:%M"),
            "assigned": (datetime.strptime(assigned, "%Y-%m-%d %H:%M")
                         if assigned else None),
            "assignee": "ali.ahmed" if assigned else ""}


class TestTicketAssignmentDelayTracker(unittest.TestCase):
    def test_ok_at_30_minutes(self):
        self.assertEqual(verdict(ticket("2026-11-20 08:00",
                                        "2026-11-20 08:30"))[0], "OK")

    def test_slow_at_31_minutes(self):
        self.assertEqual(verdict(ticket("2026-11-20 08:00",
                                        "2026-11-20 08:31"))[0], "SLOW")

    def test_slow_at_60_minutes(self):
        self.assertEqual(verdict(ticket("2026-11-20 08:00",
                                        "2026-11-20 09:00"))[0], "SLOW")

    def test_breach_at_61_minutes(self):
        self.assertEqual(verdict(ticket("2026-11-20 08:00",
                                        "2026-11-20 09:01"))[0], "BREACH")

    def test_unassigned_ticket(self):
        label, detail = verdict(ticket("2026-11-20 08:00", None))
        self.assertEqual(label, "UNASSIGNED")
        self.assertEqual(detail, "never assigned")

    def test_delay_minutes_counts_whole_minutes(self):
        self.assertEqual(delay_minutes(ticket("2026-11-20 08:00",
                                             "2026-11-20 09:10")), 70)

    def test_unassigned_delay_is_none(self):
        self.assertIsNone(delay_minutes(ticket("2026-11-20 08:00", None)))

    def test_load_tickets_reads_sample(self):
        tickets, skipped = load_tickets(os.path.join(os.path.dirname(__file__),
                                                      "sample-tickets.csv"))
        self.assertEqual(len(tickets), 6)
        self.assertEqual(skipped, 0)
        unassigned = [t for t in tickets if t["assigned"] is None]
        self.assertEqual(len(unassigned), 1)
        self.assertEqual(unassigned[0]["ticket_id"], "T-404")


if __name__ == "__main__":
    unittest.main()
