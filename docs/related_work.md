# Related Work Summary (P13)

## 1. Existing Tools & Baselines
- **Dive**: Layer-by-layer Docker image explorer (`dive --json`, `--ci`) that computes an efficiency score, wasted bytes, and files duplicated or overwritten across layers. Used in this project as the core layer-analysis engine.
- **SlimToolkit (docker-slim)**: Automated container minification tool that inspects running containers to strip unused files. Acts as a primary baseline; our framework differentiates itself through rule-based, explainable Dockerfile rewrites combined with a unified size + pull-time + CVE benchmark.
- **Google Distroless**: Minimal runtime base images containing only the application and its runtime dependencies (no shell or package manager). Used both as a target base-image option in optimization rules and as a comparison baseline.
- **Chainguard / Wolfi**: Security-focused minimal images with low CVE counts, serving as a reference baseline.
- **Plain `--squash`**: Docker build flag that flattens layers into a single layer. Used as a baseline to compare against structured multi-stage and cache-cleaning rewrites.
- **Trivy & Grype**: Vulnerability scanners for container images. Trivy serves as the primary CVE scanner (with pinned vulnerability DB versions for reproducibility), and Grype serves as a cross-check.

## 2. Research Context
- **Cimplifier: Automatically Debloating Containers** (Rastogi et al., ESEC/FSE 2017): Automatically debloats containers by partitioning and removing unnecessary files/dependencies while preserving functionality, achieving up to 95% size reduction. Link: https://dl.acm.org/doi/10.1145/3106237.3106271
- **Container CVE Studies**: Highlight how base-image bloat and uncleaned package-manager caches (`apt`, `apk`, `pip`, `npm`) inflate both image size and vulnerability counts.
- **Layer Caching Trade-off**: Fewer layers is not always strictly better because shared base layers can be cached between images; our evaluation explicitly accounts for this.
