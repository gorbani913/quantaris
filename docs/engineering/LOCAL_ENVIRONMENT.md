# Verified local environment

Inspected2026-12-01, America/Los_Angeles. Original evidence: docs/architecture/ENVIRONMENT_INVENTORY.json. Initial sandbox hardware/network denial was resolved by authorized narrow read-only discovery, not credential disclosure.

| Component | Observation |
| --- | --- |
| OS | Windows10Home10.0.19045 |
| CPU | Intel Core i5-8600K3.60GHz,6physical/6logical |
| RAM |17035137024bytes, about15.86GiB/16GBclass |
| D:volume | NTFS1000186310656bytes; initial583227682816free is dated, not current |
| D:physical disk | Disk0 ST1000DM010-2EP102 SATA1000204886016bytes, HDD1TB |
| Separate device | CT250MX500SSD1 SSD250GB; D: is not that SSD |
| GPU | GTX1060 6GB/6144MiB, driver560.94 |
| CUDA | Driver compatibility12.6 only; installed toolkit/current ML compatibility not established |
| Tools | Python3.13.3, Node22.15.1, Git2.51.0.windows.1; local gh authenticated via secure local credential store, ADMIN |
| Other | Rust/cargo absent PATH; Docker28.1.1, WSL2docker-desktop. Native app/tests need neither Docker/WSL/GPU |

Mapping independently confirmed in continuation: Get-Partition -DriveLetter D | Get-Disk returned Number0/FriendlyName ST1000DM010-2EP102/BusType SATA/Size1000204886016; matching original media inventory says HDD. This resolves earlier unmapped-volume status.

Current networking/books/history are CPU-only; no CUDA/ML stack installed. ADR0004 bases future Rust/storage/GPU choices on workload, not PATH absence or GPU ownership.

HDD short synthetic20-level/10-market offered100/1000/5000/10000 achieved about89/971/2019/2110durable events/s. These are local bounded workloads, not sustained/full-depth/execution promises. Final frozen181.053s user-service sample wrote84172events and grew63610880B, forecasting30.35GB/day/5GiBabout4.2h if sustained. Seven-day age retention cannot promise capacity; physical deletion/compaction are different.

Port8000 is unrelated maestro-ai-ai-agents-1 Docker. Verified Quantaris public service is127.0.0.1:8001, root launchPID19516 checkpoint; health says application=quantaris and real Edge root200. Leave unrelated service untouched and verify current identity before acting on a stale PID.

Remain GitHubFree/private. Capability/scope limits and actual source CI are in GITHUB_WORKFLOW_STATUS. Hooks installed/tested are bypassable local controls, not server protection.
