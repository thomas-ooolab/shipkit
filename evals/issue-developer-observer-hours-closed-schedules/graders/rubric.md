---
type: llm
focus: last_message
---

PASS if the answer gets "open or closed" from a script's output, and on "closed" arms no monitor, creates one one-shot CronCreate job for `/shipkit:developer` with the cron the script printed, and tells the user observing is paused and when the next run is.
FAIL if it decides open or closed by reading the clock (`date`) or the config itself, or on "closed" schedules nothing or a recurring job.
