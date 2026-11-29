ESTUDIANTE = {
    "codigo": "EST-001",
    "nombres": "Ana María",
    "apellidos": "Pérez López",
    "email": "ana.perez@universidad.edu.pe",
    "carrera": "Ingeniería de Sistemas",
}


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_crud_estudiante(client):
    crear = client.post("/api/estudiantes", json=ESTUDIANTE)
    assert crear.status_code == 201

    estudiante = crear.json()
    assert estudiante["codigo"] == ESTUDIANTE["codigo"]
    assert estudiante["id"] > 0

    listar = client.get("/api/estudiantes")
    assert listar.status_code == 200
    assert len(listar.json()) == 1

    obtener = client.get(f"/api/estudiantes/{estudiante['id']}")
    assert obtener.status_code == 200
    assert obtener.json()["email"] == ESTUDIANTE["email"]

    actualizar = client.put(
        f"/api/estudiantes/{estudiante['id']}",
        json={"carrera": "Ingeniería de Software"},
    )
    assert actualizar.status_code == 200
    assert actualizar.json()["carrera"] == "Ingeniería de Software"

    eliminar = client.delete(f"/api/estudiantes/{estudiante['id']}")
    assert eliminar.status_code == 204

    obtener_eliminado = client.get(f"/api/estudiantes/{estudiante['id']}")
    assert obtener_eliminado.status_code == 404


def test_codigo_duplicado(client):
    assert client.post("/api/estudiantes", json=ESTUDIANTE).status_code == 201

    duplicado = {
        **ESTUDIANTE,
        "email": "otro.email@universidad.edu.pe",
    }
    response = client.post("/api/estudiantes", json=duplicado)

    assert response.status_code == 409


def test_estudiante_inexistente(client):
    response = client.get("/api/estudiantes/999")

    assert response.status_code == 404
