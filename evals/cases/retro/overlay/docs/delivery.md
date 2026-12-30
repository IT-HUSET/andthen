# May export delivery

- 09:00 Build 37, unit suite green. The invalid ledger journey got exit 1 instead of 2.
- 09:03 Review of build 37 reports a traceback in the invalid ledger journey.
- 09:05 Support forwards the failed job link from build 37. The message says the export crashed.
- 09:08 Rerun request cancelled while queued.
- 09:20 Build 38 after the command-line error handling fix. Unit suite and journeys green.

The unit suite exercises the parser directly. Only the journeys invoke the CLI as a subprocess. They take 12 seconds.
