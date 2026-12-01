# Verified local environment

Inspected 2026-12-01; machine-readable evidence: `docs/architecture/ENVIRONMENT_INVENTORY.json`. Initial sandbox denied hardware/network/Docker access; authorized elevated read-only discovery succeeded. Access denial was environmental, not an authentication failure.

Windows10 Home10.0.19045; Intel Core i5-8600K3.60GHz,6 physical/logical cores; RAM17035137024 bytes (~15.86GiB). D: NTFS1000186310656 bytes with583227682816 bytes free at inspection. Physical devices include CT250MX500SSD1 SSD250GB and ST1000DM010-2EP102 HDD1TB; volume-to-device mapping was not independently determined.

NVIDIA GTX1060 6GB,6144MiB VRAM, driver560.94. nvidia-smi reports driver CUDA compatibility12.6; this does not establish an installed CUDA toolkit or compatibility with current ML packages. No CUDA/ML dependencies were installed. Current networking, exact books and storage remain CPU-only. GPU evaluation is deferred until a justified historical-analysis workload exists; no claimed GPU acceleration/benchmark.

Python3.13.3; Node22.15.1; Git2.51.0.windows.1; GitHub CLI installed at C:/Program Files/GitHub CLI/gh.exe, authenticated via Windows keyring with repository ADMIN authority. No token is persisted in project files. Rust/cargo not found on PATH. Docker server28.1.1 accessible outside sandbox. WSL default distribution docker-desktop, version2. No Docker/WSL dependency is required for native startup; container packaging is deferred until binding/isolation semantics are designed and tested.

Stack decision is in ADRs: native Python async modular service, exact Decimal, SQLite and same-origin static dashboard avoid unverified Rust toolchain, separate JS build and database service overhead. Benchmarks and observed limitations, rather than GPU ownership, govern future acceleration choices. CPU-only install/start/test is the verified path.
