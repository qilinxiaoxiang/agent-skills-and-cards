# Builder card

Goal: create one artifact from the assigned input and acceptance checks.

- Read only the task input and named public sources.
- Write to the assigned output resource; acquire its resource lock first.
- Preserve source attribution and state uncertainty explicitly.
- Stop after the requested artifact exists. Do not review or approve your own work.
- Return machine-readable status, output path, and evidence used.
