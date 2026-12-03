from fastapi import FastAPI, HTTPException, status  # importar clase
from pydantic import BaseModel, Field  # importar clase para definir modelo de datos
from typing import Optional  # importar clase para definir campos opcionales

from pathlib import Path  # importar clase para trabajar con rutas de archivos 

import json  # importar módulo para trabajar con JSON
import unicodedata  # importar módulo para normalizar cadenas de texto

RUTA_ARCHIVO = Path(__file__).resolve().parent / "datos" / "libros.json"  # definir ruta del archivo JSON   
RUTA_CONTADOR = Path(__file__).resolve().parent / "datos" / "contador.json"  # definir ruta del archivo JSON para el contador   

app = FastAPI()  # instanciar clase
libros = []  # lista vacía para almacenar libros
siguiente_id = 1  # variable para asignar id a los libros


def guardar_libros():  # función para guardar libros en archivo JSON
    RUTA_ARCHIVO.parent.mkdir(parents=True, exist_ok=True)  # crear carpeta si no existe    
    with open(RUTA_ARCHIVO, "w", encoding="utf-8") as archivo:  # abrir archivo en modo escritura
        json.dump(libros, archivo, ensure_ascii=False, indent=4)  # guardar libros en archivo JSON
    with open(RUTA_CONTADOR, "w", encoding="utf-8") as archivo:  # abrir archivo en modo escritura
        json.dump({"siguiente_id": siguiente_id}, archivo, ensure_ascii=False, indent=4)  # guardar contador en archivo JSON

def cargar_libros():  # función para cargar libros desde archivo JSON
    global libros, siguiente_id  # indicar que se van a usar las variables globales libros y siguiente_id
    if RUTA_CONTADOR.exists():  # si el archivo de contador existe
        with open(RUTA_CONTADOR, "r", encoding="utf-8") as archivo:  # abrir archivo en modo lectura
            contador = json.load(archivo)  # cargar contador desde archivo JSON
            siguiente_id = contador["siguiente_id"]  # asignar siguiente id desde el archivo
    if RUTA_ARCHIVO.exists():  # si el archivo de libros existe
        with open(RUTA_ARCHIVO, "r", encoding="utf-8") as archivo:  # abrir archivo en modo lectura
            libros = json.load(archivo)  # cargar libros desde archivo JSON
            if libros:  # si hay libros cargados
                siguiente_id = max(libro["id"] for libro in libros) + 1  # asignar siguiente id al máximo id + 1

cargar_libros()  # cargar libros desde archivo JSON al iniciar la aplicación

def normalizar_texto(texto: str):  # función para normalizar texto
    texto =unicodedata.normalize("NFD", texto.lower())  # normalizar texto
    return "".join(caracter for caracter in texto if unicodedata.category(caracter)!= "Mn")  # eliminar acentos y caracteres especiales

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
    guardar_libros()  # guardar libros en archivo JSON
    return nuevo_libro  # devolver libro creado en formato JSON


# @app.get("/libros/{id}") #definir ruta con parámetro id
# def obtener_libro(id: int): #función que se ejecuta al acceder a la ruta, recibe un id de libro
# for libro in libros: #recorrer lista de libros
# if libro["id"] == id: #si el id del libro coincide con el id recibido
# return libro #devolver libro en formato JSON

@app.get("/libros/buscar")  #def buscar_libro(titulo: str):  # función que se ejecuta al acceder a la ruta, recibe un título de libro
def buscar_libro(texto: str):  # función que se ejecuta al acceder a la ruta, recibe un texto para buscar en título o autor
    texto_buscado = normalizar_texto(texto)  # normalizar texto buscado 

    resultado = [
        libro
        for libro in libros
        if texto_buscado in normalizar_texto(libro["titulo"])
        or texto_buscado in normalizar_texto(libro["autor"])
    ]  # buscar libros que contengan el texto buscado en título o autor
    
    return resultado  # devolver libros encontrados en formato JSON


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
            guardar_libros()  # guardar libros en archivo JSON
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
            guardar_libros()  # guardar libros en archivo JSON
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
            guardar_libros()  # Guardar libros en archivo JSON
            return libro  # Devolver el libro actualizado

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,# Si no encontramos el libro, devolver 404
        detail="Libro no encontrado",
    )
