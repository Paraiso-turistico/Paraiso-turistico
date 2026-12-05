# Evidencias — Entrega parcial (HU-003 y HU-005)

Documento de soporte para la entrega parcial del proyecto **Paraíso Turístico**.
Aquí se indexan las pruebas, capturas y respuestas reales de la API.

## Datos de la entrega

| Dato | Valor |
|---|---|
| Repositorio | `Paraiso-turistico/Paraiso-turistico` |
| Rama | `HU-005-Crear-reserva-hospedaje` |
| Commit | `5d0061e` — *HU-005: crear reserva de hospedaje* |
| Fecha de la evidencia | 2026-12-04 |
| Servidor usado | Uvicorn en `http://127.0.0.1:8010` |
| Base de datos de la prueba | SQLite temporal (`evidencia_paraiso.db`) |

> La base de datos real `paraiso.db` **no fue modificada**. Toda la evidencia
> se generó contra una copia temporal.

## Historias demostradas

| Historia | Endpoint | Resultado |
|---|---|---|
| HU-003 — Iniciar sesión | `POST /api/v1/auth/login` | Token Bearer persistente, vence en 3600 s |
| HU-005 — Crear reserva de hospedaje | `POST /api/v1/reservas/hospedaje` | Reserva `PENDIENTE_DE_PAGO` con retención de 15 min |

La HU-005 depende de la HU-003: el `idCliente` se obtiene del token, nunca del
cuerpo de la petición.

## Inventario de archivos

| Archivo | Contenido |
|---|---|
| `01-pruebas-pytest.txt` | Salida completa de `pytest -v` (17 pruebas aprobadas) |
| `02-arranque-api.txt` | Log de arranque de Uvicorn y de cada petición HTTP |
| `transcripcion-endpoints.md` | Peticiones y respuestas reales, paso a paso |
| `respuestas/*.json` | Cuerpo JSON de cada respuesta, por caso |
| `capturas/01-swagger-general.jpeg` | Swagger UI con todos los endpoints |
| `capturas/02-swagger-endpoint-hu005.jpeg` | Detalle del endpoint de reserva |
| `../../postman/HU-005-Reserva-Hospedaje.postman_collection.json` | Colección Postman con pruebas automáticas |

## Resultados clave

| # | Caso | Petición | HTTP | Mensaje |
|---|---|---|---|---|
| 1 | Servicio disponible | `GET /health` | `200` | `Servicio disponible` |
| 2 | Login de cliente | `POST /api/v1/auth/login` | `200` | `Inicio de sesión exitoso` |
| 3 | Reserva exitosa | `POST /api/v1/reservas/hospedaje` | `201` | `Reserva de hospedaje creada` |
| 4 | Misma unidad y periodo | `POST /api/v1/reservas/hospedaje` | `409` | `La unidad no está disponible para el periodo solicitado` |
| 5 | Entrada el día de salida | `POST /api/v1/reservas/hospedaje` | `201` | Reserva creada (`[entrada, salida)`) |
| 6 | Sin token | `POST /api/v1/reservas/hospedaje` | `401` | `No autenticado` |
| 7 | Capacidad excedida | `POST /api/v1/reservas/hospedaje` | `400` | `El número de huéspedes supera la capacidad de la unidad` |
| 8 | Periodo inválido | `POST /api/v1/reservas/hospedaje` | `400` | `La salida debe ser posterior a la entrada` |
| 9 | Login de administrador | `POST /api/v1/auth/login` | `200` | `Inicio de sesión exitoso` |
| 10 | Administrador intenta reservar | `POST /api/v1/reservas/hospedaje` | `403` | `No tiene permisos para realizar esta operación` |
| 11 | HU-002 sigue operativa | `GET /api/v1/admin/proveedores` | `200` | Listado de proveedores |

### Reserva exitosa (extracto de `respuestas/04-reserva-exitosa-201.json`)

```json
{
  "mensaje": "Reserva de hospedaje creada",
  "data": {
    "idReserva": "H-1",
    "estado": "PENDIENTE_DE_PAGO",
    "noches": 2,
    "total": 360000,
    "moneda": "COP",
    "venceEn": "2026-12-04T19:55:37-05:00"
  },
  "success": true
}
```

Total calculado por el servidor: `2 noches × $180.000 = $360.000 COP`.

## Pruebas automatizadas

```text
17 passed, 1 warning in 9.22s
```

Cubren: contrato de login, credenciales inválidas, token inválido, creación
exitosa, cruce de fechas, entrada el día de salida, capacidad, periodo
inválido, unidad inexistente, falta de token, rol incorrecto, campos
obligatorios, tipos incorrectos y concurrencia.

## Cómo reproducir la evidencia

```powershell
Set-Location "C:\Users\leidy\OneDrive\Documentos\GitHub\Paraiso-turistico"

# 1. Pruebas (no tocan paraiso.db)
.\venv\Scripts\python.exe -m pytest -v

# 2. API y Swagger
.\venv\Scripts\uvicorn.exe app.main:app --reload
# Abrir http://127.0.0.1:8000/docs

# 3. Alternativa con base temporal (como se generó esta evidencia)
$env:DATABASE_URL = "sqlite:///C:/ruta/a/evidencia_paraiso.db"
.\venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8010
```

Credenciales demo:

| Rol | Correo | Contraseña |
|---|---|---|
| Cliente | `leidycamaron19@gmail.com` | `leidy!2026` |
| Administrador | `admin@paraiso.com` | `admin!2026` |

## Checklist de entrega

- [x] Arquitectura por capas (`domain → repository → service → api → main`).
- [x] HU-003: login con token Bearer persistente y expiración.
- [x] HU-005: reserva de hospedaje con las reglas de la historia.
- [x] `idCliente` derivado del token, no del cuerpo.
- [x] Total calculado en el servidor.
- [x] Retención de 15 minutos y estado `PENDIENTE_DE_PAGO`.
- [x] Validación de capacidad, fechas y unidad activa/publicada.
- [x] Manejo de errores 400, 401, 403, 404, 409, 500 y 503.
- [x] Control de concurrencia.
- [x] 17 pruebas automatizadas aprobadas.
- [x] Documentación (`README.md`, `docs/HU-005-...md`).
- [x] Colección Postman.
- [x] Capturas y respuestas reales de la API.
- [ ] Subir la rama y abrir el Pull Request (pendiente).

## Notas

- Los tokens Bearer se reemplazaron por `<token-omitido>` en los archivos
  publicados. Durante la prueba sí se usaron para autenticar las peticiones.
- La validación de *fechas de entrada pasadas* está implementada pero
  desactivada por defecto (`VALIDAR_ENTRADA_NO_PASADA=false`) para que los
  ejemplos con fechas históricas de la documentación sigan funcionando.
- La evidencia se capturó con el servidor en el puerto `8010` para no
  interferir con un servidor de desarrollo que ya usaba el puerto `8000`.
