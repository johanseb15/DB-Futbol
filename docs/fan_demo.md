# Demo pública para hinchas (ADEL-DBF-001)

La interfaz está en `GET /fan` y consume `GET /v1/public/matches` en el mismo origen. Es independiente del dashboard técnico en `frontend/`. Su diseño es provisional bajo ART-LOCK; no implica aprobación humana.

## Ejecutar localmente

Con las dependencias de `requirements.txt` ya instaladas y PostgreSQL configurado mediante `DATABASE_URL_SYNC` y `DATABASE_URL`:

```powershell
docker compose up -d postgres
python -m pipeline.runner --init-db
python scripts/seed.py
python -m uvicorn api.main:app --host 127.0.0.1 --port 8001
```

Abrir `http://127.0.0.1:8001/fan`. Para ver partidos, la base debe contener registros normalizados en `matches`, `teams`, `seasons` y `competitions`; el pipeline existente los carga. Una base sin partidos muestra el estado vacío. Si PostgreSQL falla, el endpoint responde 503 y la vista ofrece reintentar. No se usa una clave de API en el navegador.

`GET /v1/public/matches?limit=30` devuelve como máximo 100 partidos, ordenados por fecha de inicio descendente. La respuesta tiene `count` e `items`. Cada elemento incluye `id`, `competition_name`, `season_name`, `home_team_name`, `away_team_name`, `kickoff_time`, `status`, `home_score`, `away_score` y `updated_at`. Las fechas son ISO 8601, o `null` si no existen. `updated_at` es la última actualización del registro en la base; no demuestra cuándo la fuente externa publicó un cambio. Los marcadores nulos se muestran como `vs`.

## Verificación

```powershell
python -m pytest tests/unit/test_public_matches.py -q
python -m pytest -q
git diff --check
```

La prueba unitaria comprueba el contrato, las uniones SQL, el límite, la base vacía, la respuesta 503 sin detalles internos y los archivos de `/fan`. Las pruebas de integración existentes que requieren PostgreSQL se habilitan con `RUN_DB_TESTS=1`.
