# Transcripción de endpoints — HU-004

Peticiones y respuestas reales capturadas contra
`http://127.0.0.1:8010` con una base SQLite temporal. El log completo del
servidor está en `02-arranque-api.txt`.

## 1. Salud del servicio

```http
GET /health
```

**HTTP 200**

```json
{
  "mensaje": "Servicio disponible",
  "success": true
}
```

Archivo: `respuestas/01-health.json`

## 2. OpenAPI

```http
GET /openapi.json
```

La ruta `/api/v1/hospedajes/disponibilidad` aparece publicada con el método
`GET`, sus parámetros y las respuestas `200`, `400` y `503`.

Archivo: `respuestas/02-openapi-disponibilidad.json`

## 3. Caso exitoso del enunciado

```http
GET /api/v1/hospedajes/disponibilidad?ciudad=Bucaramanga&fechaEntrada=2026-11-10&fechaSalida=2026-11-12&huespedes=2
```

**HTTP 200**

```json
{
  "mensaje": "Consulta de disponibilidad exitosa",
  "data": {
    "resultados": [
      {
        "idUnidad": 51,
        "idHospedaje": 11,
        "nombre": "Hotel del Parque",
        "capacidad": 2,
        "precioNoche": 180000,
        "noches": 2,
        "totalEstimado": 360000,
        "moneda": "COP"
      }
    ],
    "totalResultados": 1
  },
  "success": true
}
```

Archivo: `respuestas/03-disponibilidad-exitosa-200.json`

## 4. Sin coincidencias

```http
GET /api/v1/hospedajes/disponibilidad?ciudad=Medellín&fechaEntrada=2026-11-10&fechaSalida=2026-11-12&huespedes=2
```

**HTTP 200**

```json
{
  "mensaje": "Consulta de disponibilidad exitosa",
  "data": {
    "resultados": [],
    "totalResultados": 0
  },
  "success": true
}
```

Archivo: `respuestas/04-sin-coincidencias-200.json`

## 5. Filtro por capacidad

```http
GET /api/v1/hospedajes/disponibilidad?ciudad=Floridablanca&fechaEntrada=2026-11-10&fechaSalida=2026-11-12&huespedes=2
```

**HTTP 200**

```json
{
  "mensaje": "Consulta de disponibilidad exitosa",
  "data": {
    "resultados": [
      {
        "idUnidad": 52,
        "idHospedaje": 12,
        "nombre": "Cabañas del Río",
        "capacidad": 4,
        "precioNoche": 250000,
        "noches": 2,
        "totalEstimado": 500000,
        "moneda": "COP"
      }
    ],
    "totalResultados": 1
  },
  "success": true
}
```

La unidad 53 (capacidad 1) se excluye porque no admite 2 huéspedes.

Archivo: `respuestas/05-filtro-capacidad-200.json`

## 6. Fecha con formato inválido

```http
GET /api/v1/hospedajes/disponibilidad?ciudad=Bucaramanga&fechaEntrada=10-11-2026&fechaSalida=2026-11-12&huespedes=2
```

**HTTP 400**

```json
{
  "mensaje": "Solicitud inválida: revise los campos obligatorios y sus tipos",
  "data": null,
  "success": false
}
```

Archivo: `respuestas/06-fecha-invalida-400.json`

## 7. Periodo inválido

```http
GET /api/v1/hospedajes/disponibilidad?ciudad=Bucaramanga&fechaEntrada=2026-11-12&fechaSalida=2026-11-10&huespedes=2
```

**HTTP 400**

```json
{
  "mensaje": "La salida debe ser posterior a la entrada",
  "data": null,
  "success": false
}
```

Archivo: `respuestas/07-periodo-invalido-400.json`

## 8. Huéspedes no positivos

```http
GET /api/v1/hospedajes/disponibilidad?ciudad=Bucaramanga&fechaEntrada=2026-11-10&fechaSalida=2026-11-12&huespedes=0
```

**HTTP 400**

```json
{
  "mensaje": "Solicitud inválida: revise los campos obligatorios y sus tipos",
  "data": null,
  "success": false
}
```

Archivo: `respuestas/08-huespedes-invalidos-400.json`

## 9. Login del cliente (prepara el caso de bloqueo)

```http
POST /api/v1/auth/login
Content-Type: application/json

{ "correo": "leidycamaron19@gmail.com", "contrasena": "leidy!2026" }
```

**HTTP 200**

```json
{
  "mensaje": "Inicio de sesión exitoso",
  "data": {
    "token": "<token-omitido>",
    "tipo": "Bearer",
    "expiraEnSegundos": 3600,
    "usuario": { "idUsuario": 1, "rol": "CLIENTE" }
  },
  "success": true
}
```

Archivo: `respuestas/09-login-cliente.json` (token redactado).

## 10. Reserva que ocupa la unidad 51

```http
POST /api/v1/reservas/hospedaje
Authorization: Bearer <token>
Content-Type: application/json

{
  "idUnidad": 51,
  "fechaEntrada": "2027-06-10",
  "fechaSalida": "2027-06-12",
  "huespedes": 2
}
```

**HTTP 201**

```json
{
  "mensaje": "Reserva de hospedaje creada",
  "data": {
    "idReserva": "H-1",
    "estado": "PENDIENTE_DE_PAGO",
    "noches": 2,
    "total": 360000,
    "moneda": "COP",
    "venceEn": "2026-12-04T20:35:51-05:00"
  },
  "success": true
}
```

Archivo: `respuestas/10-reserva-bloqueo-201.json`

## 11. La unidad ocupada ya no aparece

```http
GET /api/v1/hospedajes/disponibilidad?ciudad=Bucaramanga&fechaEntrada=2027-06-10&fechaSalida=2027-06-12&huespedes=2
```

**HTTP 200**

```json
{
  "mensaje": "Consulta de disponibilidad exitosa",
  "data": { "resultados": [], "totalResultados": 0 },
  "success": true
}
```

La reserva `PENDIENTE_DE_PAGO` con retención vigente bloquea la unidad.
Archivo: `respuestas/11-unidad-ocupada-200.json`

## 12. Entrada el día de salida

```http
GET /api/v1/hospedajes/disponibilidad?ciudad=Bucaramanga&fechaEntrada=2027-06-12&fechaSalida=2027-06-14&huespedes=2
```

**HTTP 200**

```json
{
  "mensaje": "Consulta de disponibilidad exitosa",
  "data": {
    "resultados": [
      {
        "idUnidad": 51,
        "idHospedaje": 11,
        "nombre": "Hotel del Parque",
        "capacidad": 2,
        "precioNoche": 180000,
        "noches": 2,
        "totalEstimado": 360000,
        "moneda": "COP"
      }
    ],
    "totalResultados": 1
  },
  "success": true
}
```

El periodo es `[entrada, salida)`: la reserva anterior termina el 12 y la
nueva puede entrar el 12. Archivo:
`respuestas/12-entrada-el-dia-de-salida-200.json`
