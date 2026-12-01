from fastapi import FastAPI, HTTPException, status #importar clase
from pydantic import BaseModel, Field #importar clase para definir modelo de datos

app = FastAPI() #instanciar clase
libros = [] #lista vacía para almacenar libros

class LibroEntrada(BaseModel): #definir modelo de datos para libro de entrada
    titulo: str = Field(min_length=3, max_length=100) #definir campo titulo con con longitud mínima y máxima
    autor: str = Field(min_length=3, max_length=60) #definir campo autor con con longitud mínima y máxima
    anio: int = Field(ge=1000, le=2100) #definir campo año de publicación 
    disponible: bool = Field(default=True) #definir campo disponible con valor por defecto True 


@app.get("/") #definir ruta
def inicio(): #función que se ejecuta al acceder a la ruta
    return {"message": "API de la Biblioteca!"} #devolver mensaje en formato JSON

@app.get("/libros") #definir ruta
def listar_libros(): #función que se ejecuta al acceder a la ruta, atiende a esa solicitud
    return libros #devolver lista de libros en formato JSON

@app.post("/libros", status_code=status.HTTP_201_CREATED) #definir ruta y código de estado
def crear_libro(libro: LibroEntrada): #función que se ejecuta al acceder a la ruta, recibe un libro de entrada
    nuevo_libro = libro.model_dump() #convertir libro de entrada a diccionario
    nuevo_libro["id"] = len(libros) + 1 #asignar id al libro
    libros.append(nuevo_libro) #agregar libro a la lista de libros
    return nuevo_libro #devolver libro creado en formato JSON

#@app.get("/libros/{id}") #definir ruta con parámetro id
#def obtener_libro(id: int): #función que se ejecuta al acceder a la ruta, recibe un id de libro
    #for libro in libros: #recorrer lista de libros
        #if libro["id"] == id: #si el id del libro coincide con el id recibido
            #return libro #devolver libro en formato JSON
    
@app.get("/libros/{id}") #definir ruta con parámetro id
def obtener_libro(id: int): #función que se ejecuta al acceder a la ruta, recibe un id de libro
    for libro in libros: #recorrer lista de libros
        if libro["id"] == id: #si el id del libro coincide con el id recibido
            return libro #devolver libro en formato JSON
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,  #si no se encuentra el libro, devolver error 404
        detail="Libro no encontrado") 

@app.delete("/libros/{id}", status_code=status.HTTP_204_NO_CONTENT) #definir ruta con parámetro id y código de estado
def eliminar_libro(id: int): #función que se ejecuta al acceder a la ruta, recibe un id de libro
    for libro in libros: #recorrer lista de libros
        if libro["id"] == id: #si el id del libro coincide con el id recibido
            libros.remove(libro) #eliminar libro de la lista de libros
            return #devolver nada
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,  #si no se encuentra el libro, devolver error 404
        detail="Libro no encontrado")   