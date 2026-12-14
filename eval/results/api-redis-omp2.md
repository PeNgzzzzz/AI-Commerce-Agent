# Local shopping API latency

One Uvicorn process with 4 concurrent clients over a private Unix socket. Sessions use redis. Each request opens a new session and runs one text search. The local planner uses openai/clip-vit-base-patch32 with numpy and the rules ranker.

Measured on Darwin arm64 (10 logical CPUs) with Python 3.14.4, torch 2.15.0 and OMP_NUM_THREADS=2. Each arm ran 3 times, alternating order and starting a new process each time.

| Workload | Cache | Requests | Hits | Merged waits | p50 ms | p95 ms | p99 ms | Requests/s |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| unique | off | 360 | 0 | 0 | 40.40 | 47.00 | 51.70 | 98.7 |
| unique | on | 360 | 0 | 0 | 38.62 | 46.09 | 50.74 | 101.2 |
| mixed | off | 360 | 0 | 0 | 39.48 | 46.49 | 49.21 | 100.5 |
| mixed | on | 360 | 177 | 3 | 9.52 | 49.20 | 53.62 | 163.6 |
| repeated | off | 360 | 0 | 0 | 39.05 | 45.31 | 48.09 | 101.3 |
| repeated | on | 360 | 302 | 22 | 8.61 | 37.19 | 52.36 | 321.5 |

All 1080 paired searches returned identical ordered product IDs, tools and filters. The runner stops on an HTTP error, a fallback or an unexpected tool.

Each run warms the model on eight separate prompts, then sends three disjoint batches of 120 development queries. Unique uses 120 distinct texts. Mixed uses 48 singletons and 12 prompts repeated six times each. Repeated uses 12 prompts ten times each. The first lookup of each prompt is included. Merged waits share another in-flight encoding.

Percentiles are nearest ranks over pooled client timings. Throughput divides total requests by total batch time. This excludes startup, browser rendering, external networking, images and paid services. The synthetic repetition rates do not estimate production traffic.

Benchmark SHA-256 `bb42009e79254d6fd6eecf9bb0fe83b4e245f6c5a743689cfa7c1c9479722034`. Sampling seed 42.
