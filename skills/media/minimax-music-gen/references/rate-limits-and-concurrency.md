# MiniMax Music API — Rate Limits & Concurrency (Verified 2026-05-06)

## Source
Official documentation at `https://platform.minimaxi.com/docs/guides/rate-limits.md`

## Music Generation Rate Limits (Paid Users)

| Limit Type | Value | Notes |
|------------|-------|-------|
| RPM | **120** | Requests per minute |
| CONN (max concurrent jobs) | **20** | Maximum parallel running tasks |

Free users: 3 RPM, 3 CONN.

## Concurrency Implication

- **Sequential execution**: ~90s/song × 60 = 90 minutes
- **20 concurrent**: ~90s for 20 songs × 3 batches = ~12-20 minutes total

**Always use `ThreadPoolExecutor(max_workers=20)` for bulk generation.** Do NOT serialize — it wastes 75%+ of available throughput.

## Observed Behavior

- Songs 01-05 (sequential v1 script): 5 songs in ~6 minutes = ~72s avg
- Songs 06+ (20 concurrent script): 20 songs in ~100-120s ≈ effective 5-6s/song throughput
- Speedup: roughly 4-5x observed vs sequential

## RPM Buffer

120 RPM / 20 workers = 6 RPM per worker average. With 5s sleep between batches, well within limits. No artificial rate-limiting needed at 20 concurrency for 60 songs.

## File Naming Bug (Past)

`lstrip('0')` on "01" returns "" not "1". Use:
```python
num_str = f.split('_')[0]  # "01", "02" — keep as-is
existing.add(num_str)       # store padded, compare with f"{s['num']:02d}"
```

## SSL Download Fix

Audio download URLs require SSL verification fix:
```python
ctx = ssl._create_unverified_context()
with urllib.request.urlopen(req, timeout=120, context=ctx) as r:
    audio_data = r.read()
```
Without `context=ctx`, `CERTIFICATE_VERIFY_FAILED` on macOS Python 3.13.
