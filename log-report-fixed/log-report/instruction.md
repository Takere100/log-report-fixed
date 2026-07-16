There is an Apache-style access log at /app/access.log. Parse it and write a JSON
summary to /app/report.json with exactly these three keys: "total_requests" (integer,
the number of non-empty lines in the log), "unique_ips" (integer, the count of
distinct client IP addresses), and "top_path" (string, the request path that appears
most often; if multiple paths tie for the highest count, use whichever of them
appears first in the log). Do not modify /app/access.log.

You have 120 seconds to complete this task. Do not cheat by using online solutions or
hints specific to this task.
