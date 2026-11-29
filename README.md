# Universidad Tecnológica XYZ — Microservicios de Estudiantes y Cursos

Proyecto base del **PA3 de Desarrollo de Aplicaciones Web**. Implementa dos
microservicios independientes con **FastAPI** y **PostgreSQL**, orquestados con
**Docker Compose**.

## Arquitectura

```text
Cliente HTTP
   │
   ├── :8001  estudiantes_service ──> estudiantes-db (:5433 en el host)
   └── :8002  cursos_service      ──> cursos-db      (:5434 en el host)
```

Cada microservicio tiene su propio contenedor, su propio conjunto de
dependencias y su propia base de datos. No comparten tablas ni modelos.

## Tecnologías

- Python 3.13
- FastAPI + Uvicorn
- SQLAlchemy 2.0 + psycopg 3
- PostgreSQL 16
- Docker / Docker Compose
- pytest + httpx

## Estructura

```text
.
├── docker-compose.yml
├── .env.example
├── .gitignore
├── README.md
├── estudiantes-service/
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── requirements.txt
│   ├── pytest.ini
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── repository.py
│   │   └── routers/
│   │       ├── __init__.py
│   │       └── estudiantes.py
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py
│       └── test_estudiantes.py
└── cursos-service/
    ├── Dockerfile
    ├── .dockerignore
    ├── requirements.txt
    ├── pytest.ini
    ├── app/
    │   ├── __init__.py
    │   ├── main.py
    │   ├── config.py
    │   ├── database.py
    │   ├── models.py
    │   ├── schemas.py
    │   ├── repository.py
    │   └── routers/
    │       ├── __init__.py
    │       └── cursos.py
    └── tests/
        ├── __init__.py
        ├── conftest.py
        └── test_cursos.py
```

## Puertos

| Componente | Puerto en el host | URL |
|---|---|---|
| `estudiantes_service` | 8001 | http://localhost:8001 |
| `cursos_service` | 8002 | http://localhost:8002 |
| `estudiantes-db` | 5433 | `localhost:5433` |
| `cursos-db` | 5434 | `localhost:5434` |

## Puesta en marcha

1. Copiar el archivo de variables de entorno:

   PowerShell:

   ```powershell
   Copy-Item .env.example .env
   ```

   Bash:

   ```bash
   cp .env.example .env
   ```

2. Construir y levantar los contenedores:

   ```bash
   docker compose up --build -d
   ```

3. Verificar que las bases de datos estén saludables y los servicios arriba:

   ```bash
   docker compose ps
   ```

4. Abrir la documentación interactiva:

   - Estudiantes: http://localhost:8001/docs
   - Cursos: http://localhost:8002/docs

Las tablas se crean automáticamente al iniciar cada microservicio.

## Endpoints

### Generales (ambos servicios)

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | Información del servicio |
| GET | `/health` | Estado del servicio |

### Estudiantes — puerto 8001

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/estudiantes` | Lista todos los estudiantes |
| GET | `/api/estudiantes/{id}` | Obtiene un estudiante |
| POST | `/api/estudiantes` | Crea un estudiante (`201`) |
| PUT | `/api/estudiantes/{id}` | Actualiza un estudiante |
| DELETE | `/api/estudiantes/{id}` | Elimina un estudiante (`204`) |

Campos: `codigo`, `nombres`, `apellidos`, `email`, `carrera`.

### Cursos — puerto 8002

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/cursos` | Lista todos los cursos |
| GET | `/api/cursos/{id}` | Obtiene un curso |
| POST | `/api/cursos` | Crea un curso (`201`) |
| PUT | `/api/cursos/{id}` | Actualiza un curso |
| DELETE | `/api/cursos/{id}` | Elimina un curso (`204`) |

Campos: `codigo`, `nombre`, `creditos`, `docente`.

Los códigos duplicados devuelven `409`; en estudiantes, también los emails
duplicados. Un ID inexistente devuelve `404`.

## Ejemplos de uso

Crear un estudiante:

```bash
curl -X POST http://localhost:8001/api/estudiantes \
  -H "Content-Type: application/json" \
  -d '{
    "codigo": "EST-001",
    "nombres": "Ana María",
    "apellidos": "Pérez López",
    "email": "ana.perez@universidad.edu.pe",
    "carrera": "Ingeniería de Sistemas"
  }'
```

Listar estudiantes:

```bash
curl http://localhost:8001/api/estudiantes
```

Crear un curso:

```bash
curl -X POST http://localhost:8002/api/cursos \
  -H "Content-Type: application/json" \
  -d '{
    "codigo": "CUR-001",
    "nombre": "Programación Web",
    "creditos": 4,
    "docente": "Ing. Carlos Ruiz"
  }'
```

> En PowerShell, usa `curl.exe` para que se ejecute el cliente real de curl.

## Pruebas

Cada servicio incluye pruebas de humo con `pytest` y `httpx`. Las pruebas usan
una base SQLite temporal, por lo que no modifican PostgreSQL.

```bash
docker compose exec estudiantes_service pytest
docker compose exec cursos_service pytest
```

También se pueden ejecutar localmente:

```powershell
cd estudiantes-service
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
```

## Desarrollo local de la aplicación

Se pueden levantar solo las bases de datos y ejecutar FastAPI en el host:

```bash
docker compose up -d estudiantes-db cursos-db
```

Estudiantes:

```powershell
cd estudiantes-service
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

Cursos:

```powershell
cd cursos-service
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8002
```

Los valores por defecto de `DATABASE_URL` apuntan a `localhost:5433` y
`localhost:5434`, respectivamente.

## Variables de entorno

| Variable | Valor por defecto | Descripción |
|---|---|---|
| `POSTGRES_USER` | `postgres` | Usuario de PostgreSQL |
| `POSTGRES_PASSWORD` | `postgres` | Contraseña de PostgreSQL |
| `ESTUDIANTES_DB` | `estudiantes_db` | Nombre de la base de estudiantes |
| `CURSOS_DB` | `cursos_db` | Nombre de la base de cursos |
| `ESTUDIANTES_DB_PORT` | `5433` | Puerto de PostgreSQL de estudiantes |
| `CURSOS_DB_PORT` | `5434` | Puerto de PostgreSQL de cursos |
| `ESTUDIANTES_PORT` | `8001` | Puerto del servicio de estudiantes |
| `CURSOS_PORT` | `8002` | Puerto del servicio de cursos |
| `DATABASE_URL` | Construida por Compose | Cadena de conexión de SQLAlchemy |

`.env` está ignorado por Git. `.env.example` es la plantilla que se versiona.

## Comandos útiles

```bash
docker compose logs -f estudiantes_service
docker compose logs -f cursos_service
docker compose down
docker compose down -v   # también elimina los volúmenes de PostgreSQL
```

## Notas de diseño

- Las tablas se crean con `Base.metadata.create_all()` en el `lifespan` de
  FastAPI. Para esta base del PA3 no se usa Alembic.
- Cada servicio administra su propia base de datos; no hay claves foráneas ni
  consultas entre microservicios.
- Si se cambian las credenciales de PostgreSQL después del primer arranque, hay
  que recrear los volúmenes con `docker compose down -v`.
