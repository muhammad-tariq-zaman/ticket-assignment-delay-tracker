"""Track how long helpdesk tickets waited for an assignee, from a CSV.

Usage: python3 main.py sample-tickets.csv
The CSV holds: ticket_id, subject, created_at, assigned_at, assignee
(times as YYYY-MM-DD HH:MM). A ticket is BREACH when it waited more
than 60 minutes, SLOW when it waited more than 30 minutes, OK at 30
minutes or less, and UNASSIGNED when it has no assigned_at time.
Unassigned tickets come first, then the longest waits. The average
wait of assigned tickets is shown at the end. Rows with unreadable
times are reported and skipped.
"""
import argparse
import csv
import sys
from datetime import datetime

SLOW_MINUTES = 30
BREACH_MINUTES = 60
TIME_FORMAT = "%Y-%m-%d %H:%M"


def load_tickets(path):
    tickets = []
    skipped = 0
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                created = datetime.strptime(row["created_at"].strip(),
                                            TIME_FORMAT)
            except (KeyError, TypeError, ValueError):
                skipped += 1
                continue
            raw_assigned = (row.get("assigned_at") or "").strip()
            assigned = None
            if raw_assigned:
                try:
                    assigned = datetime.strptime(raw_assigned, TIME_FORMAT)
                except ValueError:
                    skipped += 1
                    continue
            tickets.append({
                "ticket_id": row["ticket_id"], "subject": row["subject"],
                "created": created, "assigned": assigned,
                "assignee": (row.get("assignee") or "").strip(),
            })
    return tickets, skipped


def delay_minutes(ticket):
    if ticket["assigned"] is None:
        return None
    return int((ticket["assigned"] - ticket["created"]).total_seconds() // 60)


def verdict(ticket):
    delay = delay_minutes(ticket)
    if delay is None:
        return ("UNASSIGNED", "never assigned")
    if delay > BREACH_MINUTES:
        return ("BREACH", f"waited {delay} minutes")
    if delay > SLOW_MINUTES:
        return ("SLOW", f"waited {delay} minutes")
    return ("OK", f"waited {delay} minutes")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="tickets CSV file")
    args = parser.parse_args(argv)
    tickets, skipped = load_tickets(args.path)
    results = [(t, delay_minutes(t), *verdict(t)) for t in tickets]
    results.sort(key=lambda r: (r[1] is not None, -(r[1] or 0),
                                r[0]["ticket_id"]))
    print(f"Ticket assignment delay: {len(results)} tickets")
    for ticket, delay, label, detail in results:
        assignee = f" -> {ticket['assignee']}" if ticket["assignee"] else ""
        print(f"{ticket['ticket_id']} {ticket['subject']}: {label}"
              f" ({detail}){assignee}")
    counts = {v: sum(1 for _, _, label, _ in results if label == v)
              for v in ("BREACH", "SLOW", "OK", "UNASSIGNED")}
    assigned = [d for _, d, _, _ in results if d is not None]
    average = round(sum(assigned) / len(assigned)) if assigned else 0
    print(f"{counts['BREACH']} breached, {counts['SLOW']} slow, "
          f"{counts['OK']} OK, {counts['UNASSIGNED']} unassigned.")
    print(f"Average assignment delay: {average} minutes across "
          f"{len(assigned)} assigned ticket(s).")
    if skipped:
        print(f"Skipped {skipped} row(s) with unreadable times.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
