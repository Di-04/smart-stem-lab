# Incremental migration — gated phases
1. Audit: inventory, baseline branch, initial regression tests; obtain approval and verified database backup.
2. Shared STEM core: pure functions for reference logic, Ohm, cooling, energy, assessment; validate boundaries and units. Legacy reuses the same implementation.
3. FastAPI: /health, versioned catalog and simulation APIs; validate inputs, add server authorization before private endpoints.
4. PostgreSQL: inspect real schema, write additive Alembic migration with backup, row counts, identity mapping, idempotency, restore rehearsal.
5. Next.js: responsive KZ/RU UI, navigation, theory, labs and PBL; preserve downloads, role restrictions and progress.
6. Integration: typed API contracts, OIDC, server sessions, secure cookies, CSRF, rate limiting, assessment durability. Review legacy teacher ownership.
7. QA: pytest, Playwright desktop/mobile, API tests, accessibility, controlled load; no claims of success without executed results.
8. Pilot and rollout: staging, small pilot, then gradual production switch with approval. Rollback: redeploy stable legacy revision, keep schema backward compatible, restore only from verified backup if needed.
Acceptance targets (not measurements): 100% reference cases, zero known critical defects, 90+ Lighthouse target, core coverage 90%+, warm lightweight P95 <=300ms and controlled 100-user load test.
No phase 2+ implementation in this audit branch until reviewed. No infrastructure change or destructive migration.
