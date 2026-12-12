# Timestamp contract

## One rule

Every timestamp stored by the framework or an adapter is an **RFC 3339 string
with an explicit offset**. The canonical form is UTC with millisecond precision:

```text
2026-12-13T00:34:50.123+00:00
```

A naive string such as `2026-12-13T00:34:50.123` is not a valid stored value.
It is accepted only at an import boundary and must be normalized before use.

## Helpers

```python
from oaf import (
    utcnow, parse_timestamp, normalize_timestamp,
    timestamp_key, is_aware,
)

utcnow()                                  # canonical new value
normalize_timestamp("2026-12-13T08:34:50.123+08:00")
parse_timestamp("2026-12-13T00:34:50.123Z")
timestamp_key(value)                      # sort by real time
is_aware(value)                           # explicit offset present?
```

- `utcnow()` produces the only clock value for new events;
- `normalize_timestamp()` converts imports to UTC milliseconds;
- `parse_timestamp()` returns an aware UTC `datetime`;
- `timestamp_key()` is the sorting key;
- `is_aware()` checks a stored string.

## Where it applies

| Location | Requirement |
| --- | --- |
| `Event.timestamp` | canonical string |
| `StateSnapshot.timestamp` | canonical string |
| adapter imports | normalize at the boundary |
| append-only stores | preserve the canonical string |
| event replay / memory recency | sort with `timestamp_key()` |

## Why not sort ISO strings

Two correct timestamps in different offsets are not lexicographically
comparable:

```text
2026-12-13T08:34:50.123+08:00   # 00:34:50 UTC
2026-12-13T00:35:00.000+00:00   # 00:35:00 UTC
```

The string order puts the later event first. Mixed naive/aware strings are worse.
Sorting by parsed epoch avoids both failures.

## New module checklist

1. Use `oaf.time.utcnow()` for new events; never `datetime.now().isoformat()`.
2. Normalize every imported timestamp with `normalize_timestamp()`.
3. Store awareness; do not strip the offset.
4. Sort/replay with `timestamp_key()`, not `str(ts)`.
5. Add a test with a naive value, a `Z` value and a non-UTC offset.
6. Keep the public repository free of deployment-specific time zones, paths or
   character data.

The contract is also stated in the top-level README so that new environment
adapters see it before they add a module.
