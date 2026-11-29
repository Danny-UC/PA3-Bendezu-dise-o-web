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
    crear = client.post("/api/cursos", json=CURSO)
    assert crear.status_code == 201

    curso = crear.json()
    assert curso["codigo"] == CURSO["codigo"]
    assert curso["id"] > 0

    listar = client.get("/api/cursos")
    assert listar.status_code == 200
    assert len(listar.json()) == 1

    obtener = client.get(f"/api/cursos/{curso['id']}")
    assert obtener.status_code == 200
    assert obtener.json()["docente"] == CURSO["docente"]

    actualizar = client.put(
        f"/api/cursos/{curso['id']}",
        json={"creditos": 5},
    )
    assert actualizar.status_code == 200
    assert actualizar.json()["creditos"] == 5

    eliminar = client.delete(f"/api/cursos/{curso['id']}")
    assert eliminar.status_code == 204

    obtener_eliminado = client.get(f"/api/cursos/{curso['id']}")
    assert obtener_eliminado.status_code == 404


def test_codigo_duplicado(client):
    assert client.post("/api/cursos", json=CURSO).status_code == 201

    duplicado = {
        **CURSO,
        "nombre": "Base de Datos",
    }
    response = client.post("/api/cursos", json=duplicado)

    assert response.status_code == 409


def test_curso_inexistente(client):
    response = client.get("/api/cursos/999")

    assert response.status_code == 404
