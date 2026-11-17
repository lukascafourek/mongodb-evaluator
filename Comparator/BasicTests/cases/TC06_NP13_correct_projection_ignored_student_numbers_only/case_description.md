# TC06. Projection ignored for an unprojected task

The task asks to find matching students but does not specify which fields to return. The reference query returns a richer projection, while the student query returns only visible student identifiers. Since ordinary projection is ignored for this task, the result is accepted.
