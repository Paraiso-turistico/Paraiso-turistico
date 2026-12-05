# Evidencias de ejecución — HU-003 y HU-005

- **Fecha de ejecución:** 2026-12-05T00:40:37+00:00
- **Servidor:** `http://127.0.0.1:8010` (Uvicorn)
- **Base de datos:** temporal (`evidencia_paraiso.db`), no se modificó `paraiso.db`
- **Cliente HTTP:** `httpx` desde el entorno virtual del proyecto

Este documento contiene las peticiones y respuestas reales capturadas
contra la API en ejecución. Los archivos JSON individuales están en la
carpeta `respuestas/`.

---

> Los tokens Bearer fueron reemplazados por `<token-omitido>`.
> Durante la prueba se usaron para firmar las peticiones al servidor.

### 01. health
- **Petición:** `GET /health`
- **Respuesta HTTP:** `200`

**Cuerpo de respuesta:**

```json
{
  "mensaje": "Servicio disponible",
  "success": true
}
```

### 02. openapi
- **Petición:** `GET /openapi.json`
- **Respuesta HTTP:** `200`

**Cuerpo de respuesta:**

```json
{
  "titulo": "Paraíso Turístico",
  "version": "1.0.0",
  "rutas": [
    "/",
    "/api/v1/admin/proveedores",
    "/api/v1/auth/login",
    "/api/v1/reservas/hospedaje",
    "/health"
  ]
}
```

### 03. login-cliente
- **Petición:** `POST /api/v1/auth/login`
- **Respuesta HTTP:** `200`
- Credenciales: `{"correo": "leidycamaron19@gmail.com", "contrasena": "leidy!2026"}`

**Cuerpo de respuesta:**

```json
{
  "mensaje": "Inicio de sesión exitoso",
  "data": {
    "token": "<token-omitido>",
    "tipo": "Bearer",
    "expiraEnSegundos": 3600,
    "usuario": {
      "idUsuario": 1,
      "rol": "CLIENTE"
    }
  },
  "success": true
}
```

### 04. reserva-exitosa-201
- **Petición:** `POST /api/v1/reservas/hospedaje`
- **Respuesta HTTP:** `201`
- **Cabeceras enviadas:** `Authorization: Bearer <token del cliente>`
- Cuerpo enviado: `{"idUnidad": 51, "fechaEntrada": "2027-03-10", "fechaSalida": "2027-03-12", "huespedes": 2}`

**Cuerpo de respuesta:**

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

### 05. reserva-conflicto-409
- **Petición:** `POST /api/v1/reservas/hospedaje`
- **Respuesta HTTP:** `409`
- Se repite la misma unidad y el mismo periodo para forzar el cruce.

**Cuerpo de respuesta:**

```json
{
  "mensaje": "La unidad no está disponible para el periodo solicitado",
  "data": null,
  "success": false
}
```

### 06. reserva-entrada-el-dia-de-salida-201
- **Petición:** `POST /api/v1/reservas/hospedaje`
- **Respuesta HTTP:** `201`
- El periodo se maneja como [entrada, salida), así que entrar el día de salida es válido.

**Cuerpo de respuesta:**

```json
{
  "mensaje": "Reserva de hospedaje creada",
  "data": {
    "idReserva": "H-2",
    "estado": "PENDIENTE_DE_PAGO",
    "noches": 2,
    "total": 360000,
    "moneda": "COP",
    "venceEn": "2026-12-04T19:55:37-05:00"
  },
  "success": true
}
```

### 07. reserva-sin-token-401
- **Petición:** `POST /api/v1/reservas/hospedaje`
- **Respuesta HTTP:** `401`

**Cuerpo de respuesta:**

```json
{
  "mensaje": "No autenticado",
  "data": null,
  "success": false
}
```

### 08. reserva-capacidad-400
- **Petición:** `POST /api/v1/reservas/hospedaje`
- **Respuesta HTTP:** `400`
- La unidad 51 tiene capacidad para 2 huéspedes; se envían 3.

**Cuerpo de respuesta:**

```json
{
  "mensaje": "El número de huéspedes supera la capacidad de la unidad",
  "data": null,
  "success": false
}
```

### 09. reserva-periodo-invalido-400
- **Petición:** `POST /api/v1/reservas/hospedaje`
- **Respuesta HTTP:** `400`
- La fecha de salida es anterior a la de entrada.

**Cuerpo de respuesta:**

```json
{
  "mensaje": "La salida debe ser posterior a la entrada",
  "data": null,
  "success": false
}
```

### 10. login-admin
- **Petición:** `POST /api/v1/auth/login`
- **Respuesta HTTP:** `200`

**Cuerpo de respuesta:**

```json
{
  "mensaje": "Inicio de sesión exitoso",
  "data": {
    "token": "<token-omitido>",
    "tipo": "Bearer",
    "expiraEnSegundos": 3600,
    "usuario": {
      "idUsuario": 2,
      "rol": "ADMINISTRADOR"
    }
  },
  "success": true
}
```

### 11. reserva-admin-403
- **Petición:** `POST /api/v1/reservas/hospedaje`
- **Respuesta HTTP:** `403`
- El endpoint exige el rol CLIENTE.

**Cuerpo de respuesta:**

```json
{
  "mensaje": "No tiene permisos para realizar esta operación",
  "data": null,
  "success": false
}
```

### 12. proveedores-admin-200
- **Petición:** `GET /api/v1/admin/proveedores`
- **Respuesta HTTP:** `200`
- Comprueba que la HU-002 sigue operativa con el token real del login.

**Cuerpo de respuesta:**

```json
{
  "mensaje": "Listado de proveedores",
  "data": [
    {
      "idProveedor": 1,
      "nombreComercial": "Hotel del Parque",
      "documentoTributario": "900123456",
      "tipoProveedor": "HOSPEDAJE",
      "estado": "ACTIVO"
    }
  ],
  "success": true
}
```

