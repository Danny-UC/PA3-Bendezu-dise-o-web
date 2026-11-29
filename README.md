# Universidad Tecnológica XYZ — Informe técnico PA3

# Bendezu Vizarreta Danny Fernando

## Microservicios de Estudiantes y Cursos

Proyecto del **PA3 de Desarrollo de Aplicaciones Web**. La solución implementa
dos microservicios desacoplados con **FastAPI**, **SQLAlchemy 2.0**,
**PostgreSQL 16** y **Docker Compose**, con pruebas automatizadas aisladas y
documentación de la API mediante Swagger/OpenAPI.

---

## 1. Resumen de la solución

La aplicación se compone de dos servicios independientes:

- **Estudiantes Service** (`estudiantes-service/`, puerto `8001`): administra
  estudiantes con código único, nombres, apellidos, correo único y carrera.
- **Cursos Service** (`cursos-service/`, puerto `8002`): administra cursos con
  código único, nombre, créditos y docente.

Cada servicio tiene su propio código, sus propias dependencias, su propio
contenedor y su propia base de datos PostgreSQL. No existen claves foráneas ni
consultas cruzadas entre ambas bases: la comunicación entre dominios se haría,
en una ampliación futura, mediante HTTP entre microservicios.

La API sigue el estilo REST, usa JSON y devuelve los códigos `200`, `201`,
`204`, `404`, `409` y `422` según el caso.

---

## 2. Arquitectura

### 2.1 Diagrama de componentes (Mermaid)

```mermaid
flowchart LR
    subgraph Cliente["Cliente / Swagger UI"]
        UI["HTTP + JSON"]
    end

    subgraph Compose["Docker Compose: universidad-xyz-microservices"]
        E["estudiantes_service<br/>FastAPI :8001"]
        C["cursos_service<br/>FastAPI :8002"]
        EDB[("estudiantes_db<br/>PostgreSQL 16<br/>host :5433")]
        CDB[("cursos_db<br/>PostgreSQL 16<br/>host :5434")]
    end

    UI -->|"HTTP :8001"| E
    UI -->|"HTTP :8002"| C
    E -->|"SQLAlchemy + psycopg<br/>:5432 interno"| EDB
    C -->|"SQLAlchemy + psycopg<br/>:5432 interno"| CDB
```

### 2.2 Diagrama ASCII

```text
+---------------------------+
|  Cliente HTTP / Swagger   |
+------------+--------------+
             |
     +-------+-------+
     | 8001          | 8002
     v               v
+-------------+  +-------------+
| estudiantes |  |   cursos    |
|   service   |  |   service   |
+------+------+  +------+------+
       | 5432           | 5432
       v                v
+-------------+  +-------------+
| estudiantes |  |   cursos    |
|     db      |  |     db      |
+-------------+  +-------------+
```

### 2.3 Puertos y componentes

| Componente             | Contenedor             | Puerto host | Puerto interno | Base de datos    |
| ---------------------- | ---------------------- | ----------- | -------------- | ---------------- |
| Estudiantes Service    | `estudiantes_service`  | `8001`      | `8001`         | `estudiantes_db` |
| Cursos Service         | `cursos_service`       | `8002`      | `8002`         | `cursos_db`      |
| PostgreSQL estudiantes | `postgres_estudiantes` | `5433`      | `5432`         | `estudiantes_db` |
| PostgreSQL cursos      | `postgres_cursos`      | `5434`      | `5432`         | `cursos_db`      |

`docker-compose.yml` define:

- Dos contenedores PostgreSQL `postgres:16-alpine`.
- Un healthcheck `pg_isready` por base de datos.
- Volúmenes nombrados para persistir los datos.
- `depends_on` con `condition: service_healthy` para que cada servicio espere
  a que su base esté disponible.
- Variables de entorno `DATABASE_URL` construidas a partir de `.env`.
- Una red interna de Compose que permite resolver los nombres
  `estudiantes-db` y `cursos-db`.

### 2.4 Aislamiento de datos

Cada microservicio es dueño exclusivo de su base:

- `estudiantes_db` contiene únicamente la tabla `estudiantes`.
- `cursos_db` contiene únicamente la tabla `cursos`.

No hay relaciones entre tablas de distintas bases. Esto evita acoplamiento y
permite desplegar, escalar o reemplazar cada servicio de forma independiente.

---

## 3. Tecnologías utilizadas

| Tecnología              | Uso                                    |
| ----------------------- | -------------------------------------- |
| Python 3.13             | Lenguaje de ambos servicios            |
| FastAPI                 | API REST, validación y OpenAPI         |
| Uvicorn                 | Servidor ASGI                          |
| SQLAlchemy 2.0          | ORM y definición de modelos            |
| psycopg 3               | Driver PostgreSQL                      |
| Pydantic v2             | Esquemas, validación y serialización   |
| pydantic-settings       | Configuración por variables de entorno |
| PostgreSQL 16           | Persistencia                           |
| Docker / Docker Compose | Contenedores y orquestación            |
| pytest                  | Pruebas automatizadas                  |
| httpx                   | Cliente HTTP usado por `TestClient`    |
| SQLite                  | Base en memoria para pruebas aisladas  |

---

## 4. Estructura del repositorio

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

### Capas de cada microservicio

| Archivo         | Responsabilidad                               |
| --------------- | --------------------------------------------- |
| `config.py`     | Configuración y lectura de `DATABASE_URL`     |
| `database.py`   | Engine, sesión, `Base` y dependencia `get_db` |
| `models.py`     | Modelo SQLAlchemy y tabla                     |
| `schemas.py`    | Contratos Pydantic de entrada y salida        |
| `repository.py` | Acceso a datos y reglas de duplicidad         |
| `routers/`      | Endpoints REST y traducción a códigos HTTP    |
| `main.py`       | Aplicación FastAPI, `lifespan` y `/health`    |

---

## 5. Modelo de datos

### 5.1 Tabla `estudiantes`

| Campo       | Tipo SQLAlchemy | Restricciones                                 |
| ----------- | --------------- | --------------------------------------------- |
| `id`        | `Integer`       | PK, autoincremental                           |
| `codigo`    | `String(20)`    | `NOT NULL`, `UNIQUE`, indexado                |
| `nombres`   | `String(100)`   | `NOT NULL`, mínimo 2 caracteres en el esquema |
| `apellidos` | `String(100)`   | `NOT NULL`, mínimo 2 caracteres en el esquema |
| `correo`    | `String(150)`   | `NOT NULL`, `UNIQUE`, indexado, `EmailStr`    |
| `carrera`   | `String(100)`   | `NOT NULL`, mínimo 3 caracteres en el esquema |

El modelo no incluye campos adicionales como `created_at`; se respetan los
campos exactos solicitados.

### 5.2 Tabla `cursos`

| Campo      | Tipo SQLAlchemy | Restricciones                                 |
| ---------- | --------------- | --------------------------------------------- |
| `id`       | `Integer`       | PK, autoincremental                           |
| `codigo`   | `String(20)`    | `NOT NULL`, `UNIQUE`, indexado                |
| `nombre`   | `String(120)`   | `NOT NULL`, mínimo 3 caracteres en el esquema |
| `creditos` | `Integer`       | `NOT NULL`, validado entre 1 y 10             |
| `docente`  | `String(120)`   | `NOT NULL`, mínimo 3 caracteres en el esquema |

La validación de `creditos` entre 1 y 10 se realiza en Pydantic. La columna se
define como `Integer` para mantener el modelo simple y alineado con los campos
solicitados.

### 5.3 Restricciones y validaciones

- `codigo` es único en ambas tablas; la API responde `409 Conflict` si se
  intenta repetir.
- `correo` es único en estudiantes; también responde `409`.
- Los campos obligatorios faltantes, los textos demasiado cortos, los correos
  inválidos y los créditos fuera de rango producen `422 Unprocessable Entity`.
- Las tablas se crean al iniciar cada servicio mediante
  `Base.metadata.create_all(bind=engine)` dentro del `lifespan` de FastAPI.
- No se usa Alembic en esta entrega. Si se modifica el modelo, hay que recrear
  los volúmenes de PostgreSQL (`docker compose down -v`), porque
  `create_all` no altera tablas existentes.

---

## 6. API REST

### 6.1 Convenciones

- Base URL estudiantes: `http://localhost:8001`
- Base URL cursos: `http://localhost:8002`
- Formato: JSON (`application/json`).
- Documentación interactiva: `/docs` en cada servicio.
- Las rutas de colección terminan en `/`. Si se omite la barra final, FastAPI
  puede responder con una redirección `307` hacia la ruta canónica.

### 6.2 Endpoints de Estudiantes

| Método   | Ruta                | Descripción                 | Respuestas                                     |
| -------- | ------------------- | --------------------------- | ---------------------------------------------- |
| `POST`   | `/estudiantes/`     | Crea un estudiante          | `201`; `409` si código o correo existen; `422` |
| `GET`    | `/estudiantes/`     | Lista todos los estudiantes | `200`                                          |
| `GET`    | `/estudiantes/{id}` | Obtiene un estudiante       | `200`; `404`                                   |
| `PUT`    | `/estudiantes/{id}` | Actualiza parcialmente      | `200`; `404`; `409`; `422`                     |
| `DELETE` | `/estudiantes/{id}` | Elimina un estudiante       | `204`; `404`                                   |

### 6.3 Endpoints de Cursos

| Método   | Ruta           | Descripción            | Respuestas                              |
| -------- | -------------- | ---------------------- | --------------------------------------- |
| `POST`   | `/cursos/`     | Crea un curso          | `201`; `409` si el código existe; `422` |
| `GET`    | `/cursos/`     | Lista todos los cursos | `200`                                   |
| `GET`    | `/cursos/{id}` | Obtiene un curso       | `200`; `404`                            |
| `PUT`    | `/cursos/{id}` | Actualiza parcialmente | `200`; `404`; `409`; `422`              |
| `DELETE` | `/cursos/{id}` | Elimina un curso       | `204`; `404`                            |

### 6.4 Endpoints generales

| Método | Ruta      | Descripción              | Respuesta |
| ------ | --------- | ------------------------ | --------- |
| `GET`  | `/health` | Estado del servicio      | `200`     |
| `GET`  | `/`       | Información del servicio | `200`     |
| `GET`  | `/docs`   | Swagger UI               | `200`     |

### 6.5 Ejemplos JSON

#### Crear estudiante

`POST /estudiantes/`

```json
{
  "codigo": "EST-001",
  "nombres": "Ana María",
  "apellidos": "Pérez López",
  "correo": "ana.perez@universidad.edu.pe",
  "carrera": "Ingeniería de Sistemas"
}
```

Respuesta `201 Created`:

```json
{
  "codigo": "EST-001",
  "nombres": "Ana María",
  "apellidos": "Pérez López",
  "correo": "ana.perez@universidad.edu.pe",
  "carrera": "Ingeniería de Sistemas",
  "id": 1
}
```

#### Actualizar estudiante

`PUT /estudiantes/1`

```json
{
  "carrera": "Ingeniería de Software"
}
```

Respuesta `200 OK`:

```json
{
  "codigo": "EST-001",
  "nombres": "Ana María",
  "apellidos": "Pérez López",
  "correo": "ana.perez@universidad.edu.pe",
  "carrera": "Ingeniería de Software",
  "id": 1
}
```

#### Crear curso

`POST /cursos/`

```json
{
  "codigo": "CUR-001",
  "nombre": "Programación Web",
  "creditos": 4,
  "docente": "Ing. Carlos Ruiz"
}
```

Respuesta `201 Created`:

```json
{
  "codigo": "CUR-001",
  "nombre": "Programación Web",
  "creditos": 4,
  "docente": "Ing. Carlos Ruiz",
  "id": 1
}
```

#### Conflicto por duplicado

`POST /estudiantes/` con un código o correo ya registrado:

```json
{
  "detail": "Ya existe un estudiante con ese código."
}
```

Respuesta `409 Conflict`.

#### Error de validación

`POST /estudiantes/` con un correo inválido:

```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": ["body", "correo"],
      "msg": "value is not a valid email address",
      "input": "correo-invalido"
    }
  ]
}
```

Respuesta `422 Unprocessable Entity`.

#### Eliminación

`DELETE /estudiantes/1` devuelve `204 No Content` sin cuerpo. Un `GET`
posterior a `/estudiantes/1` devuelve `404 Not Found`.

---

## 7. Guía de ejecución

### 7.1 Requisitos

- Docker Desktop con Docker Compose.
- Puertos libres: `8001`, `8002`, `5433` y `5434`.
- Opcional para desarrollo local: Python 3.13 y `pip`.

### 7.2 Puesta en marcha

1. Copiar las variables de entorno de ejemplo:

   ```powershell
   Copy-Item .env.example .env
   ```

   En Bash:

   ```bash
   cp .env.example .env
   ```

2. Construir y levantar los servicios:

   ```bash
   docker compose up -d --build
   ```

3. Verificar el estado:

   ```bash
   docker compose ps
   ```

   Deben aparecer los cuatro contenedores; las dos bases PostgreSQL deben estar
   en estado `healthy`.

4. Abrir Swagger:
   - Estudiantes: <http://localhost:8001/docs>
   - Cursos: <http://localhost:8002/docs>

5. Verificar salud:

   ```bash
   curl http://localhost:8001/health
   curl http://localhost:8002/health
   ```

### 7.3 Pruebas manuales en Swagger

1. Abrir `/docs` del servicio.
2. Desplegar `POST /estudiantes/` o `POST /cursos/`.
3. Pulsar **Try it out**.
4. Reemplazar el JSON de ejemplo por uno válido.
5. Pulsar **Execute** y comprobar el `201`.
6. Probar `GET /.../` para listar, `GET /.../{id}` para consultar, `PUT` para
   actualizar y `DELETE` para eliminar.
7. Repetir un `POST` con el mismo código para comprobar el `409`.
8. Enviar un correo inválido o `creditos: 11` para comprobar el `422`.

### 7.4 Ejecución de pruebas

Dentro de los contenedores:

```bash
docker compose exec -T estudiantes_service pytest -v
docker compose exec -T cursos_service pytest -v
```

También se pueden ejecutar sin PostgreSQL, demostrando el aislamiento:

```bash
docker compose run --rm --no-deps estudiantes_service pytest -v
docker compose run --rm --no-deps cursos_service pytest -v
```

En local, desde cada carpeta:

```powershell
cd estudiantes-service
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -v
```

```powershell
cd cursos-service
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -v
```

### 7.5 Detener y recrear el esquema

```bash
docker compose down
```

Para eliminar también los datos y volver a crear las tablas:

```bash
docker compose down -v
docker compose up -d --build
```

> `create_all` no aplica migraciones. Si se cambia un modelo, hay que recrear
> los volúmenes o aplicar una migración manual.

---

## 8. Estrategia de pruebas automatizadas

### 8.1 Pruebas unitarias

Se prueba el repositorio directamente con una sesión SQLAlchemy:

- `EstudianteRepository.existe_codigo()` y `existe_correo()` detectan
  duplicados y respetan el parámetro `excluir_id`.
- `CursoRepository.existe_codigo()` detecta duplicados.

### 8.2 Pruebas de integración

Se usa `TestClient` de FastAPI contra la aplicación completa, reemplazando la
dependencia `get_db` por una sesión SQLite en memoria. Se cubre el contrato HTTP
completo: rutas, cuerpos JSON, códigos de estado y persistencia.

### 8.3 Aislamiento con SQLite en memoria

Cada `conftest.py` configura:

```python
engine = create_engine(
    "sqlite+pysqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
```

- `StaticPool` mantiene una única conexión compartida, necesaria para que la
  base en memoria sobreviva entre las sesiones de una misma prueba.
- `check_same_thread=False` permite que `TestClient` use la conexión desde su
  hilo de ejecución.
- `app.dependency_overrides[get_db]` redirige todas las peticiones a la base de
  pruebas.
- Un fixture autouse elimina y recrea las tablas antes de cada prueba.
- `TestClient(app)` se usa sin `with` para **no** ejecutar el `lifespan`, que
  intentaría conectarse a PostgreSQL. Las tablas de prueba se crean directamente
  en el engine SQLite.

### 8.4 Matriz de casos cubiertos

| Caso                                      | Resultado esperado         |
| ----------------------------------------- | -------------------------- |
| `POST` válido                             | `201` y recurso creado     |
| `POST` con código duplicado               | `409`                      |
| `POST` con correo duplicado (estudiantes) | `409`                      |
| `POST` con correo inválido                | `422`                      |
| `POST` con texto demasiado corto          | `422`                      |
| `POST` con `creditos` 0 u 11              | `422`                      |
| `POST` con campo obligatorio faltante     | `422`                      |
| `GET` listado                             | `200` y lista              |
| `GET` detalle existente                   | `200`                      |
| `GET` detalle inexistente                 | `404`                      |
| `PUT` válido                              | `200` y datos actualizados |
| `PUT` con código/correo de otro registro  | `409`                      |
| `PUT` sobre ID inexistente                | `404`                      |
| `DELETE` existente                        | `204` sin cuerpo           |
| `DELETE` inexistente                      | `404`                      |
| `GET` después de eliminar                 | `404`                      |
| Repositorio: duplicados                   | `True/False` correctos     |

---

## 9. Flujo de trabajo con Git y GitHub

### 9.1 Ramas

Se recomienda trabajar con una rama por funcionalidad:

```bash
git checkout -b feature/pa3-microservicios
```

La rama `main` se reserva para versiones estables. Los cambios se integran
mediante pull request.

### 9.2 Commits convencionales

Ejemplos:

```bash
git add estudiantes-service cursos-service
git commit -m "feat: implementar CRUD de estudiantes y cursos"

git add estudiantes-service/tests cursos-service/tests
git commit -m "test: cubrir CRUD, duplicados y validaciones"

git add README.md
git commit -m "docs: agregar informe tecnico del PA3"
```

Prefijos sugeridos: `feat`, `fix`, `test`, `docs`, `refactor`, `chore`.

### 9.3 Publicación y pull request

```bash
git push -u origin feature/pa3-microservicios
```

En GitHub:

1. Abrir un pull request desde `feature/pa3-microservicios` hacia `main`.
2. Revisar el diff y los checks.
3. Verificar que no se suban `.env`, bases SQLite ni entornos virtuales.
4. Aprobar y hacer merge.
5. Eliminar la rama remota si ya no se usa.

### 9.4 Archivos que no se versionan

`.gitignore` excluye, entre otros:

- `.env` y variantes locales.
- `.venv/`, `venv/`, `env/`.
- `__pycache__/`, `.pytest_cache/`, `.coverage`, `htmlcov/`.
- Archivos SQLite de pruebas (`*.db`, `*.sqlite`, `*.sqlite3`).
- Configuraciones locales de IDE y sistema operativo.

`.env.example` sí se versiona como plantilla.

### 9.5 Integración continua (opcional)

Como ampliación, se puede agregar un workflow de GitHub Actions que ejecute
`pytest -v` en cada servicio. Las pruebas usan SQLite en memoria, por lo que no
necesitan un servicio PostgreSQL para el pipeline.

---

## 10. Decisiones de diseño y limitaciones

- **Desacoplamiento real**: cada servicio tiene su propio modelo, repositorio,
  esquema y base de datos; no comparten código de dominio.
- **Patrón repositorio**: los routers no ejecutan consultas SQL directamente.
- **Validación en dos capas**: Pydantic valida la entrada y SQLAlchemy define
  las restricciones de la tabla (`UNIQUE`, `NOT NULL`, longitudes).
- **Sin relaciones entre servicios**: no hay matrícula ni inscripción de
  estudiantes en cursos; eso requeriría una llamada HTTP entre servicios o un
  servicio adicional.
- **Sin Alembic**: la creación inicial de tablas se hace con `create_all`. Para
  cambios de esquema en producción se recomienda incorporar migraciones.
- **Rutas con barra final**: `/estudiantes/` y `/cursos/` son las rutas
  canónicas documentadas en Swagger.
- **Pruebas aisladas**: SQLite en memoria y `dependency_overrides` permiten
  ejecutar toda la suite sin levantar PostgreSQL.

---

## 11. Resultados de validación

La implementación se validó con:

- `docker compose config` sin errores.
- Construcción y arranque de los cuatro contenedores.
- Healthchecks de PostgreSQL en estado `healthy`.
- `GET /health` y `/docs` con respuesta `200` en ambos servicios.
- `pytest -v` dentro de los contenedores: **8 pruebas de estudiantes y 7 de
  cursos, 15 en total, todas aprobadas**.
- Las mismas suites ejecutadas con `docker compose run --rm --no-deps`, sin
  PostgreSQL disponible, también pasaron: las pruebas están aisladas con SQLite
  en memoria.
- Esquema PostgreSQL verificado: `estudiantes` contiene `id`, `codigo`,
  `nombres`, `apellidos`, `correo` y `carrera`; `cursos` contiene `id`,
  `codigo`, `nombre`, `creditos` y `docente`. No existen columnas `email` ni
  `created_at`.
- Restricciones verificadas en PostgreSQL: claves primarias autoincrementales e
  índices únicos en `estudiantes.codigo`, `estudiantes.correo` y
  `cursos.codigo`.
- OpenAPI verificado: las rutas son `/estudiantes/`, `/estudiantes/{id}`,
  `/cursos/` y `/cursos/{id}`; los esquemas de respuesta incluyen `correo` y no
  incluyen `created_at`.
- Flujo CRUD real contra PostgreSQL verificado para ambas entidades, incluyendo
  `201`, `200`, `204`, `404`, `409` y `422`.
