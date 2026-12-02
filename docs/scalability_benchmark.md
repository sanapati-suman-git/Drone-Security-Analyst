# Database Scalability Benchmark

## Objective
Evaluate the performance of indexed SQLite timestamp-based video observation retrieval at increasing dataset sizes.

## Methodology
- Used an in-memory SQLite database.
- Created an index on `(source_video, timestamp_seconds)`.
- Tested datasets containing 1,000, 10,000, and 50,000 synthetic observations.
- Retrieved observations within a timestamp range and measured query execution time using Python's `time.perf_counter()`.

## Results

| Dataset size | Records retrieved | Query time |
|---:|---:|---:|
| 1,000 | 201 | 0.219 ms |
| 10,000 | 2,001 | 1.951 ms |
| 50,000 | 10,001 | 9.422 ms |

## Conclusion
The indexed SQLite query retrieved timestamp-filtered observations in under 10 milliseconds across the tested datasets. This indicates that indexed retrieval is responsive for this prototype's synthetic workloads.

## Limitations
This benchmark measures database query performance only. It does not evaluate video ingestion throughput, AI inference latency, concurrent users, persistent disk performance, or real-time drone operations. Further testing is required before making production scalability claims.