from app.repository import CursoRepository
from app.schemas import CursoCreate

CURSO = {
    "codigo": "CUR-001",
    "nombre": "Programación Web",
    "creditos": 4,
    "docente": "Ing. Carlos Ruiz",
}


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_crud_curso(client):
    crear = client.post("/cursos/", json=CURSO)
    assert crear.status_code == 201

    curso = crear.json()
    assert curso["codigo"] == CURSO["codigo"]
    assert curso["id"] > 0

    listar = client.get("/cursos/")
    assert listar.status_code == 200
    assert len(listar.json()) == 1

    obtener = client.get(f"/cursos/{curso['id']}")
    assert obtener.status_code == 200
    assert obtener.json()["docente"] == CURSO["docente"]

    actualizar = client.put(
        f"/cursos/{curso['id']}",
        json={"creditos": 5},
    )
    assert actualizar.status_code == 200
    assert actualizar.json()["creditos"] == 5

    eliminar = client.delete(f"/cursos/{curso['id']}")
    assert eliminar.status_code == 204
    assert eliminar.content == b""

    obtener_eliminado = client.get(f"/cursos/{curso['id']}")
    assert obtener_eliminado.status_code == 404

    listar_vacio = client.get("/cursos/")
    assert listar_vacio.status_code == 200
    assert listar_vacio.json() == []


def test_codigo_duplicado(client):
    assert client.post("/cursos/", json=CURSO).status_code == 201

    duplicado = {
        **CURSO,
        "nombre": "Base de Datos",
    }
    response = client.post("/cursos/", json=duplicado)

    assert response.status_code == 409


def test_actualizacion_duplicada(client):
    primero = client.post("/cursos/", json=CURSO).json()
    segundo_data = {
        **CURSO,
        "codigo": "CUR-002",
        "nombre": "Base de Datos",
    }
    segundo = client.post("/cursos/", json=segundo_data).json()

    response_codigo = client.put(
        f"/cursos/{segundo['id']}",
        json={"codigo": primero["codigo"]},
    )
    assert response_codigo.status_code == 409

    response_propio = client.put(
        f"/cursos/{segundo['id']}",
        json={"codigo": segundo["codigo"]},
    )
    assert response_propio.status_code == 200


def test_validacion_datos(client):
    creditos_cero = {**CURSO, "creditos": 0}
    assert client.post("/cursos/", json=creditos_cero).status_code == 422

    creditos_once = {**CURSO, "creditos": 11}
    assert client.post("/cursos/", json=creditos_once).status_code == 422

    nombre_corto = {**CURSO, "nombre": "AB"}
    assert client.post("/cursos/", json=nombre_corto).status_code == 422

    docente_corto = {**CURSO, "docente": "X"}
    assert client.post("/cursos/", json=docente_corto).status_code == 422

    faltante = {k: v for k, v in CURSO.items() if k != "codigo"}
    assert client.post("/cursos/", json=faltante).status_code == 422


def test_no_encontrado(client):
    assert client.get("/cursos/999").status_code == 404
    assert (
        client.put("/cursos/999", json={"creditos": 5}).status_code == 404
    )
    assert client.delete("/cursos/999").status_code == 404


def test_repository_duplicados(db_session):
    repository = CursoRepository(db_session)
    repository.crear(CursoCreate(**CURSO))

    assert repository.existe_codigo("CUR-001")
    assert not repository.existe_codigo("CUR-002")
