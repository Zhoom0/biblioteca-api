from fastapi import FastAPI
from routers import autores, libros

app = FastAPI()

app.include_router(autores.router, prefix="/autores", tags=["Autores"])
app.include_router(libros.router, prefix="/libros", tags=["Libros"])


@app.get("/")
def raiz():
    return {"mensaje": "¡Hola!"}