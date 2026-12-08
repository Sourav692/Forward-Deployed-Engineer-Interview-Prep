# Restore the ticket export job

The nightly export copies closed tickets to the knowledge store.   
Run these steps only after the on-call lead confirms the outage.



## Check the last run

Open the scheduler and find the most recent export run.
Record its start time and exit status in the incident note.

    scheduler runs --job ticket-export --last 1
    scheduler logs --job ticket-export --run latest

## Restart safely

Restart the job once. A second restart hides the original error, so collect the logs first.
If the job fails again, escalate to the data platform team with the run identifier.

## Confirm the result

Compare the exported ticket count with the helpdesk report for the same day.
A difference means some tickets were skipped. Keep the incident open until the counts match.
