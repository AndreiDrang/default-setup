---
name: json-logging
description: Create and maintain JSON-first logging for Python backends using structlog, standard-library dataclasses, and VictoriaLogs.
version: 1.2.0
license: MIT
---

# JSON-First Logging for VictoriaLogs

## Purpose

Use this skill when adding, migrating, reviewing, or maintaining logs in a Python backend that uses:

- `structlog`;
- Python standard-library `dataclasses` as the only event-schema mechanism;
- compact NDJSON written to stdout;
- VictoriaLogs from the VictoriaMetrics ecosystem.

This skill is for **VictoriaLogs only**.

## Core Principle: JSON First

Structured fields are the source of truth.

Create fields at the point where the event happens. Build the human-readable `message` from those same fields.

Never write a prose log first and then recover fields from its text.

Required direction:

```text
runtime values
    -> event dataclass
    -> structured JSON fields
    -> short human-readable message
    -> structlog
    -> stdout NDJSON
    -> VictoriaLogs
```

Forbidden direction:

```text
text message
    -> regex or string parsing
    -> guessed event type and fields
    -> JSON
```

Do not use regular expressions, `split()`, substring checks, or message templates to infer structured fields from an existing log message.

## Logging Contract

Every production log line must be one compact JSON object with these non-empty top-level fields:

```text
message
timestamp
level
event_name
service
environment
instance
```

`timestamp` must be UTC RFC 3339 with milliseconds:

```text
2026-07-23T10:15:32.481Z
```

VictoriaLogs ingestion must explicitly use:

```text
_msg_field=message
_time_field=timestamp
_stream_fields=service,environment,instance
```

Only `service`, `environment`, and `instance` are default stream fields.

## Message Rule

`message` is a short, user-friendly summary for humans.

It may contain identifiers, counts, durations, attempts, status codes, operation names, and error types. Every dynamic value included in `message` must also exist as a separate structured field in the same JSON event.

Good:

```json
{
  "message": "NetSuite search_tote attempt 2/3 failed: TimeoutError",
  "event_name": "external_api.request.attempt.failed",
  "netsuite": {
    "operation": "search_tote",
    "attempt": 2,
    "max_attempts": 3,
    "error_type": "TimeoutError"
  }
}
```

Bad:

```json
{
  "message": "NetSuite search_tote attempt 2/3 failed: TimeoutError",
  "event_name": "external_api.request.attempt.failed"
}
```

The bad event forces operators and code to parse prose to find the operation, attempt number, or error type.

Prefer generating `message` from the event dataclass fields. This prevents the message and structured data from drifting apart.

Do not put large payloads, serialized objects, stack traces, request bodies, or raw upstream responses in `message`.

## Event Modeling

### Dataclasses only

All application-owned event schemas must use standard-library dataclasses.

Required style:

```python
@dataclass(frozen=True, slots=True, kw_only=True)
class SomeEvent(LogEvent):
    ...
```

Do not use Pydantic, attrs, TypedDict, Marshmallow, handwritten JSON Schema, arbitrary dictionaries, or unrestricted logger keyword arguments as event schemas.

### Model events by meaning

Create event dataclasses by semantic outcome, not by endpoint and not by message text.

Good:

```text
http.request.completed
http.request.failed
external_api.request.attempted
external_api.request.attempt.completed
external_api.request.attempt.failed
background_job.completed
portfolio.recalculation.failed
```

Bad:

```text
get_tote_endpoint_log
pyns_message_parsed
response_regex_matched
```

### Closed values

Use one `StrEnum` as the single source of truth for a closed vocabulary.

```python
from enum import StrEnum, unique


@unique
class NetSuiteOperation(StrEnum):
    SEARCH_TOTE = "search_tote"
    SEARCH_TRANSACTION = "search_transaction"
    LOAD_ITEM_FULFILLMENT = "load_item_fulfillment"
    SAVE_ITEM_FULFILLMENT = "save_item_fulfillment"
```

Do not duplicate enum values in `Literal`, `_ALLOWED_*`, `_CHOICES`, or `_validate_choice()`.

Parse external strings into enums once at the system boundary. Do not repeat membership validation in dataclass `__post_init__()`.

The `event_name` field is itself a closed public vocabulary. Back it with one
`StrEnum` (for example `LogEventName`) and validate membership in the final
payload validator so a well-formed but unregistered name such as
`http.request.complted` is rejected. Adding an event requires adding an enum
member **and** its event dataclass; renaming an existing value is a breaking
observability change because dashboards, alerts, saved queries, and runbooks
depend on exact strings. Keep one independent test that pins the literal
string values so the enum cannot silently rename them. Foreign or third-party
logs always map to a single generic runtime event; `message` stays
human-readable and must never be parsed to recover event identity.

## JSON Shape

Maximum JSON object depth is two:

- root object: depth 1;
- one nested object: depth 2;
- deeper objects are forbidden.

Allowed:

```json
{
  "event_name": "external_api.request.attempt.failed",
  "netsuite": {
    "operation": "search_tote",
    "attempt": 2,
    "error_type": "TimeoutError"
  }
}
```

Forbidden:

```json
{
  "external_api": {
    "netsuite": {
      "request": {
        "attempt": 2
      }
    }
  }
}
```

Arrays may contain scalar values only. Arrays of objects and nested arrays are forbidden.

Field names must be stable lowercase `snake_case`. Dynamic keys are forbidden.

Omit `None` fields. Reject arbitrary mappings, arbitrary objects, and non-finite floats.

## Stream Fields

Default VictoriaLogs stream fields:

```text
service
environment
instance
```

A stream field identifies the stable log source and should remain constant for many consecutive events.

Never use request-specific, user-specific, event-specific, or business identifiers as stream fields.

Forbidden stream fields include:

```text
request_id
trace_id
user_id
job_id
entity_id
route
status_code
event_name
level
error_type
```

These remain normal searchable JSON fields.

## Producer-Side Structuring

Application-owned code must emit structured events directly where the values are available.

Good:

```python
emit_log(
    NetSuiteRequestAttemptFailed(
        operation=NetSuiteOperation.SEARCH_TOTE,
        method="POST",
        url=sanitized_url,
        attempt=2,
        max_attempts=3,
        error_type="TimeoutError",
    )
)
```

Bad:

```python
logger.warning(
    "NetSuite POST %s attempt %s/%s failed: %s",
    url,
    attempt,
    max_attempts,
    error_type,
)
```

Worse:

```python
match = NETSUITE_FAILURE_RE.fullmatch(record.getMessage())
if match:
    payload["attempt"] = int(match["attempt"])
```

Do not build processors that inspect `LogRecord.name`, `record.getMessage()`, or raw message text to classify application-owned events.

## Legacy and Third-Party Logs

Do not fake structured logging by parsing old text logs.

For application-owned legacy logs:

1. find the original producer call site;
2. identify the values available there;
3. replace the text log with an event dataclass;
4. emit structured fields directly;
5. remove the old text-only call.

For third-party libraries:

- integrate stdlib `logging` with the same JSON renderer;
- preserve the library message as a human-readable message;
- add only metadata already available without parsing, such as logger name, service, environment, instance, level, and timestamp;
- do not invent an application `event_name` or domain fields by regex-parsing third-party prose;
- if a third-party operation needs first-class queryable events, wrap the integration boundary or add application-owned events around the call.

A temporary unstructured third-party event may be marked honestly, for example:

```text
third_party.log.emitted
```

Do not label it as a precise business or integration outcome unless the application emitted that outcome directly.

## Preferred Event Pattern

Fields come first. The message is rendered from them.

```python
from dataclasses import asdict, dataclass
from enum import StrEnum, unique
from typing import ClassVar


@unique
class LogLevel(StrEnum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


@unique
class NetSuiteOperation(StrEnum):
    SEARCH_TOTE = "search_tote"
    SEARCH_TRANSACTION = "search_transaction"
    LOAD_ITEM_FULFILLMENT = "load_item_fulfillment"
    SAVE_ITEM_FULFILLMENT = "save_item_fulfillment"


@dataclass(frozen=True, slots=True, kw_only=True)
class LogEvent:
    event_name: ClassVar[str]
    level: ClassVar[LogLevel]

    def render_message(self) -> str:
        raise NotImplementedError


@dataclass(frozen=True, slots=True, kw_only=True)
class NetSuiteRequestAttemptFailed(LogEvent):
    event_name: ClassVar[str] = "external_api.request.attempt.failed"
    level: ClassVar[LogLevel] = LogLevel.WARNING

    operation: NetSuiteOperation
    method: str
    url: str
    attempt: int
    max_attempts: int
    error_type: str

    def render_message(self) -> str:
        return (
            f"NetSuite {self.operation.value} attempt "
            f"{self.attempt}/{self.max_attempts} failed: {self.error_type}"
        )
```

Every dynamic value in `render_message()` is already represented by a dataclass field.

The serializer adds the common envelope and keeps the event payload JSON-first:

```python
from dataclasses import asdict
from datetime import UTC, datetime
from enum import Enum
from typing import Any

import structlog


def utc_timestamp() -> str:
    return (
        datetime.now(UTC)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z")
    )


def normalize_value(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, dict):
        return {
            key: normalize_value(item)
            for key, item in value.items()
            if item is not None
        }
    if isinstance(value, (list, tuple)):
        return [normalize_value(item) for item in value if item is not None]
    return value


def emit_log(event: LogEvent) -> None:
    payload = normalize_value(asdict(event))
    payload.update(
        {
            "message": event.render_message(),
            "timestamp": utc_timestamp(),
            "level": event.level.value,
            "event_name": event.event_name,
            "service": settings.service,
            "environment": settings.environment,
            "instance": settings.instance,
        }
    )

    validate_log_payload(payload)

    logger = structlog.get_logger("app")
    log_method = getattr(logger, event.level.value)
    message = payload.pop("message")
    log_method(message, **payload)
```

Configure `structlog` so its positional event becomes the required `message` field:

```python
import json
import sys

import structlog


structlog.configure(
    processors=[
        structlog.processors.EventRenamer("message"),
        structlog.processors.JSONRenderer(
            serializer=json.dumps,
            ensure_ascii=False,
            allow_nan=False,
            separators=(",", ":"),
        ),
    ],
    logger_factory=structlog.WriteLoggerFactory(file=sys.stdout),
    cache_logger_on_first_use=True,
)
```

If context variables or stdlib logging integration are used, merge them before final payload validation and `EventRenamer("message")`. The final rendered dictionary must still satisfy the same contract.

Adapt dependency injection and module names to the project. Preserve the data flow: dataclass fields first, message second.

A project may use a common base envelope dataclass instead. Do not duplicate common values at every call site when they can be supplied safely by the logging infrastructure.

## Validation

Validate the final payload immediately before JSON rendering.

At minimum, reject:

- missing or blank required top-level fields;
- invalid log levels;
- timestamps without UTC timezone information;
- nesting deeper than two objects;
- arrays containing objects or arrays;
- arbitrary mappings from business code;
- unsupported objects;
- non-finite floats;
- dynamic field names;
- empty field names;
- well-formed but unregistered `event_name` values (enum membership).

Do not validate structure by parsing `message`.

Do not require a regex that proves the message matches the fields. Prefer deriving the message from event fields, as shown above.

## Sensitive Data

Use an allowlist. Log only explicitly approved values.

Never log:

- passwords;
- API keys or tokens;
- authorization headers;
- cookies or sessions;
- credentials;
- unrestricted request or response bodies;
- raw upstream payloads;
- arbitrary headers;
- ORM or model dumps;
- environment-variable dumps.

Sanitize URLs before storing them. Keep exception messages and stack traces bounded and redacted.

## Event Ownership

Emit events at the layer that knows the actual outcome.

Typical ownership:

- request middleware: canonical `http.request.completed` or `http.request.failed`;
- integration client: attempts, responses, retries, and terminal upstream failures;
- service layer: business outcomes;
- worker boundary: job completion or terminal failure;
- request or task boundary: the single exception-bearing terminal event.

Do not log the same exception at every layer.

## Agent Workflow

When asked to create a plan or implementation:

1. Read the existing logging contract first.
2. Locate the original producer call sites.
3. Identify the values available at each event source.
4. Define a small event vocabulary.
5. Define dataclasses for those events.
6. Make structured fields primary.
7. Derive short messages from event fields.
8. Configure the common envelope and VictoriaLogs mapping.
9. Replace text-only producer logs.
10. Add final-payload contract tests.
11. Audit remaining direct logger calls and regex-based log parsing.

A plan is defective if it proposes parsing existing application messages instead of changing their producers.

## Review Checklist

Reject or flag code that:

- parses log messages with regex or string operations;
- inspects logger names to infer domain outcomes;
- creates fields only after parsing prose;
- includes dynamic values in `message` without separate fields;
- treats `message` as the machine-readable source of truth;
- emits arbitrary dictionaries from business code;
- uses direct logger calls instead of event dataclasses;
- duplicates enums with `Literal` and runtime choice sets;
- validates enum membership again in `__post_init__()`;
- exceeds depth two;
- emits arrays of objects;
- uses dynamic field names;
- places high-cardinality values in stream fields;
- logs concrete routes where normalized route templates are required;
- logs secrets, bodies, headers, payload dumps, or model dumps;
- logs and re-raises the same exception repeatedly;
- sends logs synchronously to VictoriaLogs from application handlers.

## Required Tests

At minimum, test that:

1. every event renders as one valid compact JSON object;
2. all required top-level fields are present and non-empty;
3. `timestamp` is UTC RFC 3339 with milliseconds;
4. `message` is generated from event fields;
5. dynamic values shown in representative messages are also structured fields;
6. `None` values are omitted;
7. `StrEnum` values serialize as strings;
8. depth three is rejected;
9. arrays of objects are rejected;
10. unsupported objects and non-finite floats are rejected;
11. stream fields are exactly the approved low-cardinality fields;
12. sensitive values are absent;
13. request context does not leak;
14. production output contains no plain-text lines;
15. application code contains no regex-based structured-log extraction.

Do not create brittle tests that parse `message` to reconstruct fields. Test the serialized JSON directly.

## Definition of Done

The task is complete when:

- application-owned events are emitted JSON-first from their producer call sites;
- all event schemas are frozen, slotted, keyword-only dataclasses;
- `message` is a short human summary derived from structured fields;
- every dynamic message value is also a separate field;
- no application processor parses messages to recover event data;
- legacy application logs are migrated at the source;
- third-party prose is not misrepresented as precise structured outcomes;
- output is compact NDJSON to stdout;
- required fields and VictoriaLogs mappings are correct;
- stream fields are low-cardinality;
- nesting is at most two;
- sensitive data is excluded;
- final-payload validation and representative tests pass.

## Official References

- VictoriaLogs key concepts: https://docs.victoriametrics.com/victorialogs/keyconcepts/
- VictoriaLogs JSON line ingestion: https://docs.victoriametrics.com/victorialogs/data-ingestion/
- structlog documentation: https://www.structlog.org/en/stable/
- Python dataclasses: https://docs.python.org/3/library/dataclasses.html
