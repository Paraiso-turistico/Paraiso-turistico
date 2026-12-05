# Evidencias — HU-004 Consultar disponibilidad de hospedaje

Documento de soporte para la entrega parcial del proyecto **Paraíso Turístico**.
Aquí se indexan las pruebas, capturas y respuestas reales de la API para la
HU-004.

## Datos de la entrega

| Dato | Valor |
|---|---|
| Repositorio | `Paraiso-turistico/Paraiso-turistico` |
| Rama | `HU-004-Consultar-disponibilidad` |
| Commit de la historia | `30bbac4` — *HU-004: consultar disponibilidad de hospedaje* |
| Fecha de la evidencia | 2026-12-04 |
| Servidor usado | Uvicorn en `http://127.0.0.1:8010` |
| Base de datos de la prueba | SQLite temporal (`hu004_evidencia.db`) |

> La base de datos real `paraiso.db` **no fue modificada**. Toda la evidencia
> se generó contra una base temporal en
> `C:\Users\leidy\AppData\Local\Temp\opencode\hu004_evidencia.db`.

## Historia demostrada

> Dado que soy un visitante o cliente, para buscar unidades libres para mis
> fechas, quiero elegir alojamiento acorde con mis huéspedes y presupuesto.

**Endpoint:** `GET /api/v1/hospedajes/disponibilidad`  
**Actor:** visitante o cliente (público, no requiere token).

La consulta es de solo lectura: no crea retenciones ni modifica reservas.

## Inventario de archivos

| Archivo | Contenido |
|---|---|
| `01-pruebas-pytest.txt` | Salida completa de `pytest -v` (28 pruebas aprobadas) |
| `02-arranque-api.txt` | Arranque de Uvicorn y log de cada petición HTTP |
| `transcripcion-endpoints.md` | Peticiones y respuestas reales, paso a paso |
| `respuestas/*.json` | Cuerpo JSON de cada respuesta, por caso |
| `capturas/01-swagger-general.jpeg` | Swagger UI con todos los endpoints |
| `capturas/02-swagger-endpoint-hu004.jpeg` | Endpoint ejecutado desde Swagger con el JSON de respuesta |
| `../../postman/HU-004-Disponibilidad.postman_collection.json` | Colección Postman con pruebas automáticas |

## Resultados clave

| # | Caso | Petición | HTTP | Mensaje |
|---|---|---|---|---|
| 1 | Servicio disponible | `GET /health` | `200` | `Servicio disponible` |
| 2 | OpenAPI publicado | `GET /openapi.json` | `200` | Ruta documentada |
| 3 | Caso exitoso del enunciado | `GET .../disponibilidad?ciudad=Bucaramanga&fechaEntrada=2026-11-10&fechaSalida=2026-11-12&huespedes=2` | `200` | `Consulta de disponibilidad exitosa` |
| 4 | Sin coincidencias | `GET .../disponibilidad?ciudad=Medellín&...` | `200` | Lista vacía, `success=true` |
| 5 | Filtro por capacidad | `GET .../disponibilidad?ciudad=Floridablanca&...&huespedes=2` | `200` | Solo unidad 52 (capacidad 4) |
| 6 | Fecha con formato inválido | `fechaEntrada=10-11-2026` | `400` | `Solicitud inválida: revise los campos obligatorios y sus tipos` |
| 7 | Periodo inválido | entrada `2026-11-12`, salida `2026-11-10` | `400` | `La salida debe ser posterior a la entrada` |
| 8 | Huéspedes no positivos | `huespedes=0` | `400` | `Solicitud inválida: revise los campos obligatorios y sus tipos` |
| 9 | Login del cliente | `POST /api/v1/auth/login` | `200` | Token omitido en la evidencia |
| 10 | Reserva que ocupa la unidad | `POST /api/v1/reservas/hospedaje` (2027-06-10 a 2027-06-12) | `201` | `Reserva de hospedaje creada` |
| 11 | Unidad ocupada | Consulta del mismo periodo | `200` | Lista vacía |
| 12 | Entrada el día de salida | Consulta 2027-06-12 a 2027-06-14 | `200` | Unidad 51 disponible (`[entrada, salida)`) |

### Consulta exitosa (extracto de `respuestas/03-disponibilidad-exitosa-200.json`)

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

Total calculado por el servidor: `2 noches × $180.000 = $360.000 COP`.

### Sin coincidencias (extracto de `respuestas/04-sin-coincidencias-200.json`)

```json
{
  "mensaje": "Consulta de disponibilidad exitosa",
  "data": { "resultados": [], "totalResultados": 0 },
  "success": true
}
```

Una lista vacía no se confunde con un fallo: el HTTP es `200` y
`success=true`.

## Pruebas automatizadas

```text
28 passed, 1 warning in 14.35s
```

Las 11 pruebas de la HU-004 cubren:

| Caso | Prueba |
|---|---|
| Éxito y contrato exacto | `test_disponibilidad_exitosa_contrato` |
| Sin coincidencias | `test_sin_coincidencias_devuelve_lista_vacia` |
| Ciudad sin distinguir mayúsculas | `test_ciudad_es_case_insensitive` |
| Filtro por capacidad | `test_filtra_por_capacidad` |
| Formato de fecha inválido | `test_fecha_con_formato_invalido_devuelve_400` |
| Periodo inválido | `test_salida_no_posterior_a_entrada_devuelve_400` |
| Huéspedes no positivos | `test_huespedes_no_positivo_devuelve_400` |
| Reserva vigente bloquea la unidad | `test_reserva_vigente_bloquea_la_unidad` |
| Entrada el día de salida | `test_entrada_el_dia_de_salida_es_disponible` |
| Retención vencida no bloquea | `test_retencion_vencida_no_bloquea` |
| Unidad no publicada no aparece | `test_unidad_no_publicada_no_aparece` |

Las 17 pruebas anteriores (HU-002, HU-003 y HU-005) siguen aprobadas.

## Cómo reproducir la evidencia

```powershell
Set-Location "C:\Users\leidy\OneDrive\Documentos\GitHub\Paraiso-turistico"

# 1. Pruebas (no tocan paraiso.db)
.\venv\Scripts\python.exe -m pytest -v

# 2. API con base temporal, para no tocar paraiso.db
$env:DATABASE_URL = "sqlite:///C:/Users/leidy/AppData/Local/Temp/opencode/hu004_evidencia.db"
$env:VALIDAR_ENTRADA_NO_PASADA = "false"
.\venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8010

# 3. Swagger
# Abrir http://127.0.0.1:8010/docs
```

Credenciales demo usadas solo para el caso de bloqueo (HU-005):

| Rol | Correo | Contraseña |
|---|---|---|
| Cliente | `leidycamaron19@gmail.com` | `leidy!2026` |
| Administrador | `admin@paraiso.com` | `admin!2026` |

## Checklist de la historia

- [x] `GET /api/v1/hospedajes/disponibilidad` expuesto y documentado en OpenAPI.
- [x] Periodo `[entrada, salida)`: se permite entrar el día en que otro huésped sale.
- [x] Solo unidades publicadas, activas y con capacidad suficiente.
- [x] Sin coincidencias: `200`, `success=true`, `resultados: []`.
- [x] La disponibilidad se revalida al reservar (HU-005).
- [x] Respuesta exitosa con `mensaje`, `data` y `success`.
- [x] Sin datos sensibles en la respuesta.
- [x] Validación de formato `YYYY-MM-DD` y huéspedes enteros positivos.
- [x] Estimación calculada con la tarifa del servidor.
- [x] Consulta de solo lectura: no bloquea recursos ni modifica datos.
- [x] Errores `400`, `500` y `503` con mensajes seguros.
- [x] 28 pruebas automatizadas aprobadas.
- [x] Documentación (`README.md`, `docs/HU-004-...md`).
- [x] Colección Postman.
- [x] Capturas y respuestas reales de la API.
- [ ] Subir la rama y abrir el Pull Request (pendiente).

## Notas

- El token Bearer del login se reemplazó por `<token-omitido>` en
  `respuestas/09-login-cliente.json`.
- La validación de *fecha de entrada pasada* está implementada en el dominio,
  pero se controla con `VALIDAR_ENTRADA_NO_PASADA` (por defecto `false`) para
  que el ejemplo de la historia con fechas de noviembre de 2026 siga
  funcionando. En producción se recomienda `true`.
- La evidencia se capturó en el puerto `8010` para no interferir con el
  servidor de desarrollo que ya usaba el puerto `8000`.
