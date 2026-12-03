# API Biblioteca

API REST desarrollada con **Python y FastAPI** como trabajo práctico integrador.

## Funcionalidades

- Listar libros.
- Registrar nuevos libros.
- Consultar libros por ID.
- Actualizar libros mediante PUT y PATCH.
- Eliminar libros.
- Filtrar por autor y disponibilidad.
- Paginar resultados.
- Buscar libros por título o autor, sin distinguir mayúsculas, minúsculas ni acentos.
- Validar datos con Pydantic.
- Detectar libros duplicados.
- Persistir la información en archivos JSON.

## Tecnologías

- Python 3.11
- FastAPI
- Pydantic
- Uvicorn

## Instalación

Clonar el repositorio:

```powershell
git clone https://github.com/Gab-001/api-biblioteca.git
cd api-biblioteca
```

Crear y activar el entorno virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instalar dependencias:

```powershell
pip install -r requirements.txt
```

## Ejecución

Iniciar el servidor:

```powershell
uvicorn main:app --reload
```

Abrir la documentación interactiva de Swagger:

http://127.0.0.1:8000/docs

## Persistencia

Los libros se almacenan en `datos/libros.json`.

El archivo `datos/contador.json` conserva el siguiente identificador disponible, evitando reutilizar IDs eliminados.

## Endpoints principales

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | Mensaje de bienvenida |
| GET | `/libros` | Listar, filtrar y paginar |
| POST | `/libros` | Crear un libro |
| GET | `/libros/buscar?texto=...` | Buscar libros |
| GET | `/libros/{id}` | Consultar un libro |
| PUT | `/libros/{id}` | Actualización completa |
| PATCH | `/libros/{id}` | Actualización parcial |
| DELETE | `/libros/{id}` | Eliminar un libro |

## Documentación

FastAPI genera automáticamente la documentación OpenAPI, disponible mediante Swagger UI en `/docs`.
