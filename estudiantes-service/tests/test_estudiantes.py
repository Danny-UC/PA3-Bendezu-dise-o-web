from app.repository import EstudianteRepository
from app.schemas import EstudianteCreate

ESTUDIANTE = {
    "codigo": "EST-001",
    "nombres": "Ana María",
    "apellidos": "Pérez López",
    "correo": "ana.perez@universidad.edu.pe",
    "carrera": "Ingeniería de Sistemas",
}


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_crud_estudiante(client):
    crear = client.post("/estudiantes/", json=ESTUDIANTE)
    assert crear.status_code == 201

    estudiante = crear.json()
    assert estudiante["codigo"] == ESTUDIANTE["codigo"]
    assert estudiante["correo"] == ESTUDIANTE["correo"]
    assert estudiante["id"] > 0

    listar = client.get("/estudiantes/")
    assert listar.status_code == 200
    assert len(listar.json()) == 1

    obtener = client.get(f"/estudiantes/{estudiante['id']}")
    assert obtener.status_code == 200
    assert obtener.json()["correo"] == ESTUDIANTE["correo"]

    actualizar = client.put(
        f"/estudiantes/{estudiante['id']}",
        json={"carrera": "Ingeniería de Software"},
    )
    assert actualizar.status_code == 200
    assert actualizar.json()["carrera"] == "Ingeniería de Software"

    eliminar = client.delete(f"/estudiantes/{estudiante['id']}")
    assert eliminar.status_code == 204
    assert eliminar.content == b""

    obtener_eliminado = client.get(f"/estudiantes/{estudiante['id']}")
    assert obtener_eliminado.status_code == 404

    listar_vacio = client.get("/estudiantes/")
    assert listar_vacio.status_code == 200
    assert listar_vacio.json() == []


def test_codigo_duplicado(client):
    assert client.post("/estudiantes/", json=ESTUDIANTE).status_code == 201

    duplicado = {
        **ESTUDIANTE,
        "correo": "otro.correo@universidad.edu.pe",
    }
    response = client.post("/estudiantes/", json=duplicado)

    assert response.status_code == 409


def test_correo_duplicado(client):
    assert client.post("/estudiantes/", json=ESTUDIANTE).status_code == 201

    duplicado = {
        **ESTUDIANTE,
        "codigo": "EST-002",
    }
    response = client.post("/estudiantes/", json=duplicado)

    assert response.status_code == 409


def test_actualizacion_duplicada(client):
    primero = client.post("/estudiantes/", json=ESTUDIANTE).json()
    segundo_data = {
        **ESTUDIANTE,
        "codigo": "EST-002",
        "correo": "luis.torres@universidad.edu.pe",
    }
    segundo = client.post("/estudiantes/", json=segundo_data).json()

    response_codigo = client.put(
        f"/estudiantes/{segundo['id']}",
        json={"codigo": primero["codigo"]},
    )
    assert response_codigo.status_code == 409

    response_correo = client.put(
        f"/estudiantes/{segundo['id']}",
        json={"correo": primero["correo"]},
    )
    assert response_correo.status_code == 409

    response_propio = client.put(
        f"/estudiantes/{segundo['id']}",
        json={
            "codigo": segundo["codigo"],
            "correo": segundo["correo"],
        },
    )
    assert response_propio.status_code == 200


def test_validacion_datos(client):
    correo_invalido = {**ESTUDIANTE, "correo": "correo-invalido"}
    assert client.post("/estudiantes/", json=correo_invalido).status_code == 422

    nombre_corto = {**ESTUDIANTE, "nombres": "A"}
    assert client.post("/estudiantes/", json=nombre_corto).status_code == 422

    faltante = {k: v for k, v in ESTUDIANTE.items() if k != "correo"}
    assert client.post("/estudiantes/", json=faltante).status_code == 422


def test_no_encontrado(client):
    assert client.get("/estudiantes/999").status_code == 404
    assert (
        client.put("/estudiantes/999", json={"carrera": "Otra"}).status_code
        == 404
    )
    assert client.delete("/estudiantes/999").status_code == 404


def test_repository_duplicados(db_session):
    repository = EstudianteRepository(db_session)
    repository.crear(EstudianteCreate(**ESTUDIANTE))

    assert repository.existe_codigo("EST-001")
    assert repository.existe_correo("ana.perez@universidad.edu.pe")
    assert not repository.existe_codigo("EST-002")
    assert not repository.existe_correo("otro@universidad.edu.pe")
