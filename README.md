# Biblioteca API

API REST para la gestión de un catálogo bibliográfico. Permite administrar autores y libros con una relación uno-a-muchos, aplicando validación de datos en la entrada y reglas de integridad referencial en la capa de negocio.

Construida con **FastAPI**, **SQLAlchemy** y **Pydantic v2**, siguiendo convenciones REST y usando códigos de estado HTTP semánticamente correctos para cada situación.

---

## Características

### Gestión de autores
- Crear autores con nombre y nacionalidad opcional.
- Listar todos los autores o consultar uno por su `id`.
- Actualización parcial (`PATCH`): se modifican únicamente los campos enviados; los omitidos conservan su valor.
- Eliminación protegida: **un autor con libros asociados no puede borrarse**, para preservar la integridad referencial.

### Gestión de libros
- Crear libros verificando que el autor referenciado exista.
- Listar todos los libros o consultar uno por su `id`.
- Actualización parcial, incluida la reasignación a otro autor (validando que el nuevo autor exista).
- Eliminación directa, sin dependencias que bloqueen la operación.

### Validaciones
- Los campos obligatorios no pueden enviarse como `null` ni como cadena vacía en una actualización.
- Los identificadores y el año deben ser enteros positivos.
- Las claves foráneas se verifican contra la base antes de escribir.
- Los errores se devuelven con el código HTTP que corresponde a cada categoría: `404` para recursos inexistentes, `409` para conflictos de estado, `422` para datos no procesables.

### Documentación automática
FastAPI genera la especificación OpenAPI a partir de los esquemas Pydantic, disponible en dos interfaces interactivas sin configuración adicional.

---

## Tecnologías

| Tecnología | Uso |
|---|---|
| **Python 3.10+** | Lenguaje base (requiere 3.10 o superior por la sintaxis `str \| None`) |
| **FastAPI** | Framework web, enrutamiento y generación de OpenAPI |
| **Pydantic v2** | Validación de datos, serialización y esquemas de entrada/salida |
| **SQLAlchemy** | ORM y capa de acceso a datos |
| **SQLite** | Motor de base de datos (archivo local, sin servidor) |
| **Uvicorn** | Servidor ASGI |

---

## Instalación

### Requisitos previos
- Python 3.10 o superior
- `pip` y `venv` (incluidos en la instalación estándar de Python)

### Pasos

**1. Clonar el repositorio**

```bash
git clone https://github.com/Zhoom0/biblioteca-api.git
cd biblioteca-api
```

**2. Crear el entorno virtual**

```bash
python -m venv venv
```

**3. Activarlo**

En Linux o macOS:
```bash
source venv/bin/activate
```

En Windows (PowerShell):
```powershell
venv\Scripts\Activate.ps1
```

En Windows (CMD):
```cmd
venv\Scripts\activate.bat
```

**4. Instalar las dependencias**

```bash
pip install -r requirements.txt
```

**5. Ejecutar el servidor**

Desde el directorio `biblioteca_api/`:

```bash
fastapi dev main.py
```

La API queda disponible en `http://127.0.0.1:8000`.

La base de datos SQLite (`biblioteca.db`) se crea automáticamente al iniciar si no existe, junto con sus tablas.

### Documentación interactiva

Con el servidor en marcha:

| Interfaz | URL |
|---|---|
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| Esquema OpenAPI | http://127.0.0.1:8000/openapi.json |

Swagger UI permite probar todos los endpoints desde el navegador, sin necesidad de un cliente externo.

---

## Estructura del proyecto

```
biblioteca_api/
├── routers/
│   ├── __init__.py
│   ├── autores.py      # Endpoints del recurso /autores
│   └── libros.py       # Endpoints del recurso /libros
├── database.py         # Motor, sesión, modelos ORM y dependencia get_db
├── models.py           # Esquemas Pydantic de entrada y salida
├── main.py             # Instancia de FastAPI y registro de routers
├── requirements.txt
├── .gitignore
└── biblioteca.db       # Generada automáticamente en la primera ejecución
```

### Organización del código

La aplicación separa responsabilidades en tres capas:

- **`database.py`** define los modelos SQLAlchemy (`Autor`, `Libro`) y la dependencia `get_db()`, que abre una sesión por petición y garantiza su cierre mediante `try/finally`.
- **`models.py`** contiene los esquemas Pydantic. Cada operación tiene el suyo: los de creación exigen los campos obligatorios, los de actualización los declaran opcionales, y los de respuesta definen exactamente qué se expone al cliente.
- **`routers/`** agrupa los endpoints por recurso mediante `APIRouter`, montados en `main.py` con sus prefijos y etiquetas correspondientes.

---

## Endpoints

### Autores

| Método | Ruta | Descripción | Éxito | Errores |
|---|---|---|---|---|
| `POST` | `/autores` | Crear un autor | `201` | `422` |
| `GET` | `/autores` | Listar todos los autores | `200` | — |
| `GET` | `/autores/{autor_id}` | Consultar un autor | `200` | `404` |
| `PATCH` | `/autores/{autor_id}` | Actualizar parcialmente | `200` | `404`, `422` |
| `DELETE` | `/autores/{autor_id}` | Eliminar un autor | `204` | `404`, `409` |

### Libros

| Método | Ruta | Descripción | Éxito | Errores |
|---|---|---|---|---|
| `POST` | `/libros` | Crear un libro | `201` | `422` |
| `GET` | `/libros` | Listar todos los libros | `200` | — |
| `GET` | `/libros/{libro_id}` | Consultar un libro | `200` | `404` |
| `PATCH` | `/libros/{libro_id}` | Actualizar parcialmente | `200` | `404`, `422` |
| `DELETE` | `/libros/{libro_id}` | Eliminar un libro | `204` | `404` |

---

## Modelo de datos

```
Autor 1 ──────< N Libro
```

### Autor

| Campo | Tipo | Restricción |
|---|---|---|
| `id` | `int` | Clave primaria, autoincremental |
| `nombre` | `str` | Obligatorio |
| `nacionalidad` | `str` | Opcional |

### Libro

| Campo | Tipo | Restricción |
|---|---|---|
| `id` | `int` | Clave primaria, autoincremental |
| `titulo` | `str` | Obligatorio |
| `anio` | `int` | Opcional |
| `autor_id` | `int` | Obligatorio, clave foránea a `autores.id` |

---

## Ejemplos de uso

### Crear un autor

```bash
curl -X POST http://127.0.0.1:8000/autores \
  -H "Content-Type: application/json" \
  -d '{"nombre": "Pablo Neruda", "nacionalidad": "Chileno"}'
```

```json
{
  "id": 1,
  "nombre": "Pablo Neruda",
  "nacionalidad": "Chileno"
}
```

### Crear un libro

```bash
curl -X POST http://127.0.0.1:8000/libros \
  -H "Content-Type: application/json" \
  -d '{"titulo": "Veinte poemas de amor", "anio": 1924, "autor_id": 1}'
```

```json
{
  "id": 1,
  "titulo": "Veinte poemas de amor",
  "anio": 1924,
  "autor_id": 1
}
```

### Actualización parcial

Solo se envían los campos que se desean modificar. El resto conserva su valor:

```bash
curl -X PATCH http://127.0.0.1:8000/autores/1 \
  -H "Content-Type: application/json" \
  -d '{"nacionalidad": "Chile"}'
```

```json
{
  "id": 1,
  "nombre": "Pablo Neruda",
  "nacionalidad": "Chile"
}
```

El campo `nombre` no aparecía en la petición, por lo que permanece intacto.

### Eliminación bloqueada por integridad referencial

```bash
curl -X DELETE http://127.0.0.1:8000/autores/1
```

```json
{
  "detail": "No puedes borrar un autor con libros publicados."
}
```

Respuesta: `409 Conflict`. El autor tiene libros asociados y no puede eliminarse hasta que se reasignen o se borren.

### Error de validación

```bash
curl -X PATCH http://127.0.0.1:8000/libros/1 \
  -H "Content-Type: application/json" \
  -d '{"titulo": ""}'
```

```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": ["body", "titulo"],
      "msg": "String should have at least 1 character",
      "input": ""
    }
  ]
}
```

Respuesta: `422 Unprocessable Content`. El campo `loc` indica con precisión dónde falló la validación.

---

## Decisiones de diseño

### Códigos de estado

Cada error se clasifica según **dónde está el problema**, no según su gravedad:

| Código | Significado en esta API | Ejemplo |
|---|---|---|
| `404` | El recurso solicitado no existe | `GET /autores/999` |
| `409` | La petición es válida, pero el estado actual del recurso impide completarla | Borrar un autor con libros |
| `422` | La petición está bien formada, pero su contenido no es procesable | `titulo` vacío, o `autor_id` que no existe |

La distinción entre `409` y `422` es deliberada: el primero señala un conflicto con el estado del servidor —que el cliente puede resolver reasignando o borrando los libros— mientras que el segundo señala un problema en los datos enviados.

### PATCH en lugar de PUT

Las actualizaciones usan `PATCH` con semántica de modificación parcial. Los esquemas de actualización declaran todos sus campos como opcionales y el endpoint aplica únicamente los que el cliente envió, distinguiendo entre *"campo omitido"* (se conserva el valor actual) y *"campo enviado como `null`"* (se rechaza si la columna es obligatoria).

Esto evita el riesgo característico de `PUT`: que un cliente con una copia desactualizada del recurso sobrescriba campos que no pretendía tocar.

### Validación en dos capas

- **Esquemas Pydantic** — validan la *forma* de los datos (tipos, longitudes, rangos) antes de que la petición llegue al endpoint, devolviendo `422` con mensajes precisos por campo.
- **Endpoints** — validan el *estado* del sistema (existencia de recursos, dependencias entre entidades), algo que los esquemas no pueden conocer.

A esto se suma la restricción `nullable=False` en el modelo SQLAlchemy, que actúa como última garantía a nivel de base de datos.

### Esquemas separados por operación

Cada operación tiene su propio esquema en lugar de reutilizar uno genérico. `AutorCrear` exige el nombre, `AutorActualizar` lo hace opcional pero prohíbe vaciarlo, y `AutorRespuesta` define exactamente qué campos se exponen. Este último detalle importa: FastAPI filtra la respuesta según el `response_model`, de modo que ningún campo interno se filtra por accidente.

---

## Mejoras futuras

- [ ] Endpoint `GET /autores/{autor_id}/libros` para consultar los libros de un autor
- [ ] Paginación en los listados (`skip` / `limit`)
- [ ] Filtros y búsqueda por título, autor o año
- [ ] Manejo de `IntegrityError` para cubrir condiciones de carrera
- [ ] Migraciones de esquema con Alembic
- [ ] Suite de tests con `pytest` y `TestClient`
- [ ] Configuración por variables de entorno
- [ ] Migración a PostgreSQL para entornos de producción

---

## Licencia

MIT