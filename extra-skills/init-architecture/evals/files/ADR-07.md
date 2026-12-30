# ADR 07: Queue report rendering

Status: Accepted

Report rendering can exceed the gateway timeout. All formats must be queued and rendered outside the HTTP request path.
