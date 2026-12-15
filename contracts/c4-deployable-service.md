# C4 Deployable service

Stub 0.1.0. Owner: Uriel.

Every service Eden deploys ships these files in its module folder:

| File | Holds |
| --- | --- |
| `compose.yaml` | The service definition Coolify or plain Docker Compose runs |
| `.env.example` | Every variable with a placeholder value, never a real secret |
| A healthcheck | Declared in `compose.yaml`; exits non-zero when the service is unhealthy |
| A backup note | What state the service keeps, where, and how restic restores it |
