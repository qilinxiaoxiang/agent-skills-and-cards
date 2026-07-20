# Scheduler card

Goal: turn one repeatable workflow into a bounded, observable timed job.

- Specify cadence, time zone, working directory, timeout, overlap policy, state, and success signal.
- Invoke one idempotent command through a native scheduler already available on the host.
- Keep secrets out of schedule definitions and logs; name required environment variables only.
- Run the command once in the target environment before installation.
- Verify the registered next fire and the durable result of the first real run.
- Return the platform adapter, recovery path, and exact actions still requiring human approval.
