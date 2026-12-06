# API testing

`make test` runs the API unit suite and web tests. API tests enforce 90% coverage
for `app.domain` and `app.application`; container-dependent tests use the
`integration` marker.

Integration tests require a Docker daemon and start isolated PostgreSQL 16
containers through Testcontainers. Run them in a Docker-enabled environment
with `cd apps/api && pytest -m integration --no-cov`.
