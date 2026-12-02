from fastapi import FastAPI, HTTPException, status  # importar clase
from pydantic import BaseModel, Field  # importar clase para definir modelo de datos
from typing import Optional  # importar clase para definir campos opcionales

app = FastAPI()  # instanciar clase
libros = []  # lista vacía para almacenar libros
siguiente_id = 1  # variable para asignar id a los libros


class LibroEntrada(BaseModel):  # definir modelo de datos para libro de entrada
    titulo: str = Field(
        min_length=3, max_length=100
    )  # definir campo titulo con con longitud mínima y máxima
    autor: str = Field(
        min_length=3, max_length=60
    )  # definir campo autor con con longitud mínima y máxima
    anio: int = Field(ge=1000, le=2100)  # definir campo año de publicación
    disponible: bool = Field(
        default=True
    )  # definir campo disponible con valor por defecto True

class LibroParcial(BaseModel):  # definir modelo de datos para libro parcial
    titulo: Optional[str] = Field(
        default=None, min_length=3, max_length=100
    )  # definir campo titulo con con longitud mínima y máxima
    autor: Optional[str] = Field(
        default=None, min_length=3, max_length=60
    )  # definir campo autor con con longitud mínima y máxima
    anio: Optional[int] = Field(
        default=None, ge=1000, le=2100
    )  # definir campo año de publicación
    disponible: Optional[bool] = Field(
        default=None
    )  # definir campo disponible con valor por defecto True


@app.get("/")  # definir ruta
def inicio():  # función que se ejecuta al acceder a la ruta
    return {"message": "API de la Biblioteca!"}  # devolver mensaje en formato JSON


@app.get("/libros")
def listar_libros(
    autor: Optional[str] = None,
    disponible: Optional[bool] = None,
    desde: int = 0,
    limite: int = 100,
):
    resultado = libros

    if autor is not None: # filtrar por autor, si fue indicado
        resultado = [
            libro for libro in resultado if libro["autor"].lower() == autor.lower()
        ]

    if disponible is not None:  # Filtrar por disponibilidad, si fue indicada
        resultado = [libro for libro in resultado if libro["disponible"] == disponible]

    # Aplicar paginación
    resultado = resultado[desde:desde + limite]

    return resultado


# @app.post(
#     "/libros", status_code=status.HTTP_201_CREATED
# )  # definir ruta y código de estado
# def crear_libro(
#     libro: LibroEntrada,
# ):  # función que se ejecuta al acceder a la ruta, recibe un libro de entrada
#     global siguiente_id  # indicar que se va a usar la variable global siguiente_id
#     nuevo_libro = libro.model_dump()  # convertir libro de entrada a diccionario
#     nuevo_libro["id"] = siguiente_id  # asignar id al libro

#     siguiente_id += 1  # incrementar id para el siguiente libro

#     libros.append(nuevo_libro)  # agregar libro a la lista de libros
#     return nuevo_libro  # devolver libro creado en formato JSON

@app.post("/libros", status_code=status.HTTP_201_CREATED)  # definir ruta y código de estado
def crear_libro(
    libro: LibroEntrada,
):  # función que se ejecuta al acceder a la ruta, recibe un libro de entrada
    global siguiente_id  # indicar que se va a usar la variable global siguiente_id

    for existente in libros:  # Verificar si el libro ya existe
        if (
            existente["titulo"].lower() == libro.titulo.lower()
            and existente["autor"].lower() == libro.autor.lower()
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="El libro ya existe",
            )
    nuevo_libro = libro.model_dump()  # convertir libro de entrada a diccionario
    nuevo_libro["id"] = siguiente_id  # asignar id al libro
    siguiente_id += 1  # incrementar id para el siguiente libro

    libros.append(nuevo_libro)  # agregar libro a la lista de libros
    return nuevo_libro  # devolver libro creado en formato JSON


# @app.get("/libros/{id}") #definir ruta con parámetro id
# def obtener_libro(id: int): #función que se ejecuta al acceder a la ruta, recibe un id de libro
# for libro in libros: #recorrer lista de libros
# if libro["id"] == id: #si el id del libro coincide con el id recibido
# return libro #devolver libro en formato JSON


@app.get("/libros/{id}")  # definir ruta con parámetro id
def obtener_libro(
    id: int,
):  # función que se ejecuta al acceder a la ruta, recibe un id de libro
    for libro in libros:  # recorrer lista de libros
        if libro["id"] == id:  # si el id del libro coincide con el id recibido
            return libro  # devolver libro en formato JSON
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,  # si no se encuentra el libro, devolver error 404
        detail="Libro no encontrado",
    )


@app.delete(
    "/libros/{id}", status_code=status.HTTP_204_NO_CONTENT
)  # definir ruta con parámetro id y código de estado
def eliminar_libro(
    id: int,
):  # función que se ejecuta al acceder a la ruta, recibe un id de libro
    for libro in libros:  # recorrer lista de libros
        if libro["id"] == id:  # si el id del libro coincide con el id recibido
            libros.remove(libro)  # eliminar libro de la lista de libros
            return  # devolver nada
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,  # si no se encuentra el libro, devolver error 404
        detail="Libro no encontrado",
    )


@app.put("/libros/{id}")  # definir ruta con parámetro id
def actualizar_libro(
    id: int, datos: LibroEntrada
):  # función que se ejecuta al acceder a la ruta, recibe un id de libro y los datos del libro a actualizar
    for libro in libros:
        if libro["id"] == id:
            libro.update(datos.model_dump())  # actualizar libro con los datos recibidos
            return libro  # devolver libro actualizado en formato JSON

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Libro no encontrado",
    )


@app.patch("/libros/{id}")  # Definir ruta con parámetro id
def actualizar_libro_parcial(id: int, datos: LibroParcial):

    cambios = datos.model_dump(exclude_unset=True) # Convertir solamente los campos enviados a diccionario

    if any(value is None for value in cambios.values()): # Verificar que no se hayan enviado valores nulos
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Los campos no pueden ser nulos",
        )

    for libro in libros: # Buscar el libro por su ID
        if libro["id"] == id:
            libro.update(cambios)  # Actualizar los campos recibidos
            return libro  # Devolver el libro actualizado

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,# Si no encontramos el libro, devolver 404
        detail="Libro no encontrado",
    )
