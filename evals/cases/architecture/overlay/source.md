# Recovery after a spreadsheet locks the report

Compare the shipped fixed retry, capped backoff (waits of 1, 2, 3, 3 seconds) and a lock-file handshake. The analysts' environment is described in `docs/month-close.md`. No new service, setting or dependency. You may tune the waits or retry count. Weight recovery 5, operability 3 and cost 2.

Use this timing model. A write starts at time zero. Every attempt takes 400 ms and succeeds if the lock has cleared by its start. Waits begin after a failure. No other time elapses. Succeed for locks clearing at 2, 4 and 8 seconds. For a permanent lock finish within 12 seconds, including the last attempt. Show the attempt times or equivalent arithmetic for the choice.
