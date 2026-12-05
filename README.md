# Paraíso Turístico — API de Web Services

API REST en **FastAPI** para conectar clientes con proveedores turísticos
(hospedaje, restaurantes y recreación). El proyecto se construye por
historias de usuario y sigue una **arquitectura de capas**:

```text
api/         → rutas HTTP (solo reciben y responden)
service/     → lógica de negocio y coordinación
domain/      → modelos y reglas del negocio
repository/  → acceso a datos (SQLAlchemy)
core/        → base de datos, seguridad y datos iniciales
```

## Requisitos

- Python 3.10 o superior
- Git

## Instalación

```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

## Ejecutar

```bash
uvicorn app.main:app --reload
```

- API: <http://127.0.0.1:8000>
- Swagger: <http://127.0.0.1:8000/docs>
- Salud: <http://127.0.0.1:8000/health>

La base de datos SQLite (`paraiso.db`) se crea automáticamente al arrancar.
También se cargan datos demo para poder probar las historias.

## Cuentas demo

| Rol | Correo | Contraseña |
|---|---|---|
| Cliente | `leidycamaron19@gmail.com` | `leidy!2026` |
| Administrador | `admin@paraiso.com` | `admin!2026` |

> Las cuentas y el token se crean automáticamente. En producción se deben
> cambiar las credenciales y desactivar la carga de datos demo.

## Historias implementadas

| Historia | Endpoint | Estado |
|---|---|---|
| HU-002 Registrar proveedor | `POST /api/v1/admin/proveedores` | Implementada |
| HU-003 Iniciar sesión | `POST /api/v1/auth/login` | Implementada |
| HU-004 Consultar disponibilidad | `GET /api/v1/hospedajes/disponibilidad` | Implementada |
| HU-005 Crear reserva de hospedaje | `POST /api/v1/reservas/hospedaje` | Implementada |

### HU-003 — Iniciar sesión

```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "correo": "leidycamaron19@gmail.com",
  "contrasena": "leidy!2026"
}
```

El token devuelto se usa como `Authorization: Bearer <token>` en las
demás historias. Vence a los 3600 segundos.

### HU-004 — Consultar disponibilidad de hospedaje

Endpoint público (no requiere token):

```http
GET /api/v1/hospedajes/disponibilidad?ciudad=Bucaramanga&fechaEntrada=2026-11-10&fechaSalida=2026-11-12&huespedes=2
```

Devuelve las unidades publicadas y activas con capacidad suficiente para
el periodo. El periodo se maneja como `[entrada, salida)`, por lo que se
permite entrar el día en que otro huésped sale. Si no hay coincidencias
responde `200` con `resultados: []`. La consulta no bloquea recursos ni
modifica reservas.

Datos demo:

| Unidad | Hospedaje | Ciudad | Capacidad | Precio/noche |
|---|---|---|---|---|
| 51 | Hotel del Parque | Bucaramanga | 2 | $180.000 |
| 52 | Cabañas del Río | Floridablanca | 4 | $250.000 |
| 53 | Cabañas del Río | Floridablanca | 1 | $120.000 |

### HU-005 — Crear reserva de hospedaje

```http
POST /api/v1/reservas/hospedaje
Authorization: Bearer <token-de-cliente>
Content-Type: application/json

{
  "idUnidad": 51,
  "fechaEntrada": "2026-11-10",
  "fechaSalida": "2026-11-12",
  "huespedes": 2
}
```

La unidad 51 (`Hotel del Parque`, capacidad 2, $180.000 por noche) se
carga como dato demo. El total se calcula en el servidor y el cliente
se obtiene del token, nunca del cuerpo de la petición.

## Pruebas

```bash
pytest -q
```

Las pruebas cubren login, consulta de disponibilidad (contrato, filtros,
capacidad, cruces, retenciones y unidad no publicada), creación exitosa de
reserva, cruce de fechas, capacidad, datos inválidos, falta de token, rol
incorrecto y concurrencia. Usan una base temporal, por lo que no modifican
`paraiso.db`.

## Variables de entorno

| Variable | Descripción | Valor por defecto |
|---|---|---|
| `DATABASE_URL` | Cadena de conexión SQLAlchemy | `sqlite:///./paraiso.db` |
| `VALIDAR_ENTRADA_NO_PASADA` | Rechaza fechas de entrada anteriores a hoy | `false` |

> `VALIDAR_ENTRADA_NO_PASADA` queda en `false` para que los ejemplos con
> fechas históricas de la documentación sigan funcionando en la demo.
> En producción se recomienda activarla (`true`).

## Flujo de trabajo en Git

El repositorio usa una rama por historia:

```bash
git checkout -b HU-005-Crear-reserva-hospedaje
git add .
git commit -m "HU-005: crear reserva de hospedaje"
git push -u origin HU-005-Crear-reserva-hospedaje
```

Luego se abre el Pull Request hacia `main`.
