from sqlalchemy import create_engine, Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, Session

engine = create_engine("sqlite:///biblioteca.db")
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# DEPENDENCIA PARA APIs
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class Autor(Base):
    __tablename__ = "autores"
    id = Column(Integer, primary_key=True)
    nombre = Column(String, nullable=False)
    nacionalidad = Column(String)

class Libro(Base):
    __tablename__ = "libros"
    id = Column(Integer, primary_key=True)
    titulo = Column(String, nullable=False)
    anio = Column(Integer)
    autor_id = Column(Integer, ForeignKey("autores.id"), nullable=False)

Base.metadata.create_all(engine)