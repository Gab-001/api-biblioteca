from fastapi import FastAPI #importar clase

app = FastAPI() #instanciar clase

@app.get("/") #definir ruta
def inicio(): #función que se ejecuta al acceder a la ruta
    return {"message": "API de la Biblioteca!"} #devolver mensaje en formato JSON