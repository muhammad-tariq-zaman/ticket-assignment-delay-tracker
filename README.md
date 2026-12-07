# ticket-assignment-delay-tracker

Track how long helpdesk tickets waited for an assignee from a CSV: BREACH over 60 minutes, SLOW over 30, OK 30 or less, UNASSIGNED when never assigned.

Sample input is included (sample-tickets.csv).

## How to run

```sh
python3 main.py sample-tickets.csv
```

## Example output

```
Ticket assignment delay: 6 tickets
T-404 New laptop request: UNASSIGNED (never assigned)
T-402 VPN not connecting: BREACH (waited 65 minutes) -> sara.khan
T-406 Wi-Fi dead zone: BREACH (waited 65 minutes) -> usman.ali
T-403 Printer offline: SLOW (waited 35 minutes) -> bilal.hussain
T-405 Email sync issue: OK (waited 30 minutes) -> hina.raza
T-401 Password reset: OK (waited 15 minutes) -> ali.ahmed
2 breached, 1 slow, 2 OK, 1 unassigned.
Average assignment delay: 42 minutes across 5 assigned ticket(s).
```

Standard library only. Run the tests with `python3 -m unittest discover`.
