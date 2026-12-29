# Scope, Methodology & Research Questions (P13)

## 1. Scope Decision
Deleting layers directly from a finished image usually breaks it because each layer depends on the ones below it. Therefore, the optimiser will **not** blindly delete layers. Instead, it will:
1. **Rewrite the Dockerfile**: multi-stage build, slim/distroless/alpine base swap (where compatible), merged `RUN` steps with package-manager cache cleanup, and `.dockerignore` generation.
2. **Optional squash + prune**: flatten/squash the image and remove unused files, verified by a smoke test.

Every optimization rule is gated by a **smoke test** (container starts and health endpoint or command returns expected output). Any rule that breaks the image is dropped and recorded.

## 2. Research Questions
- **RQ1**: How much smaller do images get, per rule and overall?
- **RQ2**: How much faster are pulls under different network speeds (unthrottled, 100 Mbps, 10 Mbps)?
- **RQ3**: How much do CVE counts drop, by severity (Critical/High/Medium/Low)?
- **RQ4**: How does the tool compare with SlimToolkit, distroless, and `--squash`?
- **RQ5**: Do optimised images still work (smoke-test pass rate)?

## 3. Benchmark Subjects
15 small sample applications built on popular base images:
`python`, `node`, `golang`, `openjdk`, `nginx`, `ruby`, `php`, `rust`, `dotnet`, `alpine`, `ubuntu`, `debian`, `postgres`, `redis`, `httpd`.
