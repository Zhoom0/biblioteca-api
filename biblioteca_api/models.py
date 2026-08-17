from pydantic import BaseModel, Field, field_validator

# CREAR AUTOR (POST)
class AutorCrear(BaseModel):
    nombre: str
    nacionalidad: str | None = None


# AUTOR RESPUESTA
class AutorRespuesta(BaseModel):
    id: int
    nombre: str
    nacionalidad: str | None
    model_config = {"from_attributes": True}

# AUTOR ACTUALIZAR (PATCH)
class AutorActualizar(BaseModel):
    nombre: str | None = Field(default=None, min_length=1)
    nacionalidad: str | None = Field(default=None, min_length=1)

    @field_validator("nombre")
    @classmethod
    def nombre_no_nulo(cls, v):
        if v is None:
            raise ValueError("El nombre no puede ser nulo.")
        return v
    
# LIBRO ACTUALIZAR
class LibroActualizar(BaseModel):
    titulo: str | None = Field(default=None, min_length=1)
    anio: int | None = Field(default=None, gt=0)
    autor_id: int | None = Field(default=None, gt=0)

    @field_validator("titulo")
    @classmethod
    def titulo_no_nulo(cls, v):
        if v is None:
            raise ValueError("El Titulo no puede ser nulo.")
        return v

    @field_validator("autor_id")
    @classmethod
    def autor_id_no_nulo(cls, v):
        if v is None:
            raise ValueError("El libro debe estar asignado a un Autor.")
        return v

# CREAR LIBRO (POST)
class LibroCrear(BaseModel):
    titulo: str
    anio: int | None = None
    autor_id: int


# LIBRO RESPUESTA
class LibroRespuesta(BaseModel):
    id: int
    titulo: str
    anio: int | None
    autor_id: int
    model_config = {"from_attributes": True}