# HU-005 — Crear reserva de hospedaje

## Historia

> Dado que soy un cliente autenticado, para reservar una unidad disponible,
> quiero asegurar temporalmente mi alojamiento mientras pago.

**Módulo:** Gestión de Hospedaje / Reservas de hospedaje  
**Endpoint:** `POST /api/v1/reservas/hospedaje`  
**Actor:** cliente autenticado (rol `CLIENTE`)

## Flujo implementado

1. El cliente envía `idUnidad`, fechas y número de huéspedes.
2. La API valida el token Bearer y obtiene `idCliente` de la sesión.
3. El repositorio consulta la unidad, su capacidad y tarifa.
4. El dominio valida que la salida sea posterior a la entrada.
5. El servicio calcula las noches y el total con la tarifa del servidor.
6. El repositorio revalida disponibilidad y guarda la reserva en una
   transacción protegida por un candado.
7. Se devuelve el código, el importe y el vencimiento de la retención
   (15 minutos). La reserva queda `PENDIENTE_DE_PAGO`, no confirmada.

## Capas y archivos

| Capa | Archivo | Responsabilidad |
|---|---|---|
| API | `app/api/reservas.py` | Recibe la petición y traduce errores a HTTP |
| Servicio | `app/service/hospedaje_service.py` | Valida, calcula noches/total y orquesta |
| Dominio | `app/domain/hospedaje.py` | Contrato de entrada y regla del periodo |
| Dominio | `app/domain/excepciones.py` | Errores de negocio |
| Repositorio | `app/repository/hospedaje_repository.py` | Consulta y guarda la reserva |
| Repositorio | `app/repository/models.py` | Tablas `hospedaje`, `unidad_hospedaje`, `reserva_hospedaje` |
| Seguridad | `app/core/security.py` | Token de sesión y dependencia de rol |

## Contrato

### Entrada

```json
{
  "idUnidad": 51,
  "fechaEntrada": "2026-11-10",
  "fechaSalida": "2026-11-12",
  "huespedes": 2
}
```

### Respuesta exitosa — HTTP 201

```json
{
  "mensaje": "Reserva de hospedaje creada",
  "data": {
    "idReserva": "H-1",
    "estado": "PENDIENTE_DE_PAGO",
    "noches": 2,
    "total": 360000,
    "moneda": "COP",
    "venceEn": "2026-12-04T19:45:32-05:00"
  },
  "success": true
}
```

### Errores

| Código | Cuándo | Mensaje |
|---|---|---|
| 400 | Salida no posterior a la entrada | `La salida debe ser posterior a la entrada` |
| 400 | Huéspedes superan la capacidad | `El número de huéspedes supera la capacidad de la unidad` |
| 400 | Falta un campo o el tipo es incorrecto | `Solicitud inválida: revise los campos obligatorios y sus tipos` |
| 401 | Sin token o token inválido | `No autenticado` |
| 403 | El usuario no es cliente | `No tiene permisos para realizar esta operación` |
| 404 | La unidad no existe o no está publicada | `La unidad solicitada no existe` |
| 409 | Cruce con reserva o retención vigente | `La unidad no está disponible para el periodo solicitado` |
| 503 | Base de datos no disponible | `Servicio temporalmente no disponible. Intente nuevamente más tarde.` |
| 500 | Error inesperado | `Ocurrió un error inesperado. Intente nuevamente más tarde.` |

## Reglas de negocio

- El periodo se maneja como `[entrada, salida)`: si otro huésped sale el
  10, se permite entrar el 10.
- Solo se consideran unidades activas y publicadas.
- La capacidad de la unidad se valida antes de reservar.
- El total se calcula con `precio_noche` de la base de datos, nunca con
  un precio enviado por el navegador.
- La retención dura 15 minutos. Una retención vencida se marca `VENCIDA`
  y deja de bloquear la unidad.
- La reserva no se considera confirmada hasta que exista el pago (HU-009).
- La creación se serializa con un candado y se revalida dentro de la
  transacción para evitar sobreasignaciones ante solicitudes simultáneas.

## Decisiones

1. **`idCliente` sale del token.** El cuerpo no acepta `idCliente`, lo que
   evita que un cliente reserve a nombre de otro.
2. **Fechas pasadas.** La regla está implementada, pero desactivada por
   defecto con `VALIDAR_ENTRADA_NO_PASADA=false` para que los ejemplos de
   la documentación (fechas de noviembre de 2026) sigan funcionando.
3. **Concurrencia.** SQLite y una sola instancia de Uvicorn: un candado
   local más la revalidación en la transacción garantizan que solo una
   solicitud simultánea gane. Para múltiples réplicas se debe migrar a
   PostgreSQL y usar bloqueo de fila o restricciones de exclusión.
4. **Compatibilidad.** Se conservan los tokens históricos `token-admin` y
   `token-cliente` para no romper pruebas anteriores; los endpoints nuevos
   usan el token real del login.

## Pruebas

```bash
pytest -q
```

Resultado esperado: **17 pruebas aprobadas**.

| Caso | Prueba |
|---|---|
| Éxito y contrato | `test_crear_reserva_exitosa` |
| Cruce de fechas | `test_unidad_no_disponible_por_cruce` |
| Entrada el día de salida | `test_entrada_al_salir_de_otra_reserva_es_permitida` |
| Capacidad | `test_huespedes_superan_capacidad` |
| Periodo inválido | `test_salida_no_posterior_a_entrada` |
| Unidad inexistente | `test_unidad_inexistente` |
| Sin token | `test_sin_token_devuelve_401` |
| Rol incorrecto | `test_administrador_no_puede_crear_reserva` |
| Campo ausente / tipo incorrecto | `test_campo_obligatorio_ausente_devuelve_400`, `test_tipo_incorrecto_devuelve_400` |
| Concurrencia | `test_concurrencia_solo_una_reserva_gana` |

## Probar con curl

```bash
# 1. Login
curl -X POST http://127.0.0.1:8000/api/v1/auth/login ^
  -H "Content-Type: application/json" ^
  -d "{\"correo\":\"leidycamaron19@gmail.com\",\"contrasena\":\"leidy!2026\"}"

# 2. Crear reserva (reemplazar TOKEN)
curl -X POST http://127.0.0.1:8000/api/v1/reservas/hospedaje ^
  -H "Content-Type: application/json" ^
  -H "Authorization: Bearer TOKEN" ^
  -d "{\"idUnidad\":51,\"fechaEntrada\":\"2026-11-10\",\"fechaSalida\":\"2026-11-12\",\"huespedes\":2}"
```
