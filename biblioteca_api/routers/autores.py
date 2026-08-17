from fastapi import APIRouter, HTTPException, status, Depends
from database import Autor, Libro, get_db
from models import AutorCrear, AutorRespuesta, AutorActualizar
from sqlalchemy.orm import Session

router = APIRouter()

# CREAR UN AUTOR
@router.post("", response_model=AutorRespuesta, status_code=status.HTTP_201_CREATED)
def crear_autor(autor: AutorCrear, db: Session = Depends(get_db)):
    nuevo = Autor(nombre = autor.nombre, nacionalidad = autor.nacionalidad)
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo

# VER TODOS LOS AUTORES
@router.get("", response_model=list[AutorRespuesta], status_code=status.HTTP_200_OK)
def listar_autores(db: Session = Depends(get_db)):
    return db.query(Autor).all()

# VER A UN AUTOR POR ID
@router.get("/{autor_id}", response_model=AutorRespuesta, status_code=status.HTTP_200_OK)
def ver_autor(autor_id: int, db: Session = Depends(get_db)):
    autor = db.query(Autor).filter(Autor.id == autor_id).first()
    if autor is None:
        raise HTTPException(status_code=404, detail="Autor no encontrado.")
    return autor

# BORRAR AUTOR (DELETE)
@router.delete("/{autor_id}", status_code=status.HTTP_204_NO_CONTENT)
def borrar_autor(autor_id: int, db: Session = Depends(get_db)):
    autor = db.query(Autor).filter(Autor.id == autor_id).first()
    if autor is None:
        raise HTTPException(status_code=404, detail="Autor no encontrado.")
    tiene_libros = db.query(Libro).filter(Libro.autor_id == autor.id).first()
    if tiene_libros is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="No puedes borrar un autor con libros publicados.")
    db.delete(autor)
    db.commit()

# MODIFICAR AUTOR (PATCH)
@router.patch("/{autor_id}", response_model=AutorRespuesta, status_code=status.HTTP_200_OK)
def actualizar_autor(autor_id: int, datos: AutorActualizar, db: Session = Depends(get_db)):
    autor = db.query(Autor).filter(Autor.id == autor_id).first()
    if autor is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Autor no encontrado.")

    cambios = datos.model_dump(exclude_unset=True)
    for campo, valor in cambios.items():
        setattr(autor, campo, valor)

    db.commit()
    db.refresh(autor)
    return autor