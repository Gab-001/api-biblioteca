from fastapi import FastAPI #importar clase

app = FastAPI() #instanciar clase
libros = [] #lista vacía para almacenar libros

@app.get("/") #definir ruta
def inicio(): #función que se ejecuta al acceder a la ruta
    return {"message": "API de la Biblioteca!"} #devolver mensaje en formato JSON

@app.get("/libros") #definir ruta
def listar_libros(): #función que se ejecuta al acceder a la ruta, atiende a esa solicitud
    return libros #devolver lista de libros en formato JSON