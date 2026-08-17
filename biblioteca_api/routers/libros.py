from fastapi import APIRouter, HTTPException, status, Depends
from database import Libro, Autor, get_db
from models import LibroCrear, LibroRespuesta, LibroActualizar
from sqlalchemy.orm import Session

router = APIRouter()

# CREAR UN Libro
@router.post("", response_model=LibroRespuesta, status_code=status.HTTP_201_CREATED)
def crear_libro(libro: LibroCrear, db: Session = Depends(get_db)):
    autor_existe = db.query(Autor).filter(Autor.id == libro.autor_id).first()
    if autor_existe is None:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Autor no encontrado.")
    nuevo = Libro(titulo = libro.titulo, anio = libro.anio, autor_id = libro.autor_id)
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo

# VER TODOS LOS LIBROS
@router.get("", response_model=list[LibroRespuesta], status_code=status.HTTP_200_OK)
def listar_libros(db: Session = Depends(get_db)):
    return db.query(Libro).all()

# VER UN LIBRO POR ID
@router.get("/{libro_id}", response_model=LibroRespuesta, status_code=status.HTTP_200_OK)
def ver_libro(libro_id: int, db: Session = Depends(get_db)):
    libro = db.query(Libro).filter(Libro.id == libro_id).first()
    if libro is None:
        raise HTTPException(status_code=404, detail="Libro no encontrado.")
    return libro

# BORRAR LIBRO (DELETE)
@router.delete("/{libro_id}", status_code=status.HTTP_204_NO_CONTENT)
def borrar_libro(libro_id: int, db: Session = Depends(get_db)):
    libro = db.query(Libro).filter(Libro.id == libro_id).first()
    if libro is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Libro no encontrado.")
    db.delete(libro)
    db.commit()

# MODIFICAR LIBRO (PATCH)
@router.patch("/{libro_id}", response_model=LibroRespuesta, status_code=status.HTTP_200_OK)
def actualizar_libro(libro_id: int, datos: LibroActualizar, db: Session = Depends(get_db)):
    libro = db.query(Libro).filter(Libro.id == libro_id).first()
    if libro is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Libro no encontrado.")
    
    cambios = datos.model_dump(exclude_unset=True)
    if "autor_id" in cambios:
        autor_existe = db.query(Autor).filter(Autor.id == cambios["autor_id"]).first()
        if autor_existe is None:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="El autor al que se intenta cambiar no se ha encontrado.")

    for campo, valor in cambios.items():
        setattr(libro, campo, valor)

    db.commit()
    db.refresh(libro)
    return libro