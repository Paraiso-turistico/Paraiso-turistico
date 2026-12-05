# HU-004 — Consultar disponibilidad de hospedaje

## Historia

> Dado que soy un visitante o cliente, para buscar unidades libres para mis
> fechas, quiero elegir alojamiento acorde con mis huéspedes y presupuesto.

**Módulo:** Gestión de Hospedaje / Reservas de hospedaje  
**Endpoint:** `GET /api/v1/hospedajes/disponibilidad`  
**Actor:** visitante o cliente (endpoint público, no requiere token)

## Flujo implementado

1. El usuario envía ciudad, fechas y número de huéspedes como *query params*.
2. La API valida el formato `YYYY-MM-DD` y que `huespedes` sea un entero positivo.
3. El dominio exige que la salida sea posterior a la entrada y que la entrada
   no sea pasada (esta última configurable, ver decisiones).
4. El repositorio obtiene las unidades activas y publicadas de la ciudad.
5. El repositorio obtiene las reservas confirmadas o con retención vigente
   que cruzan el periodo.
6. El servicio filtra por capacidad y descarta las unidades ocupadas.
7. El total estimado se calcula con la tarifa del servidor.
8. La API responde `200` con `mensaje`, `data` y `success`. La consulta no
   bloquea recursos ni modifica datos.

## Capas y archivos

| Capa | Archivo | Responsabilidad |
|---|---|---|
| API | `app/api/hospedajes.py` | Recibe los query params y traduce errores a HTTP |
| Servicio | `app/service/hospedaje_service.py` | Valida, filtra y calcula la estimación |
| Dominio | `app/domain/hospedaje.py` | `ConsultaDisponibilidad` y reglas de periodo |
| Dominio | `app/domain/excepciones.py` | Errores de negocio |
| Repositorio | `app/repository/hospedaje_repository.py` | Unidades y reservas que bloquean |
| Repositorio | `app/repository/models.py` | Tablas de hospedaje y reservas |

## Contrato

### Entrada (query params)

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `ciudad` | texto | No | Ciudad del hospedaje |
| `fechaEntrada` | fecha `YYYY-MM-DD` | Sí | Inicio del periodo |
| `fechaSalida` | fecha `YYYY-MM-DD` | Sí | Fin del periodo |
| `huespedes` | entero > 0 | Sí | Cantidad de huéspedes |

```http
GET /api/v1/hospedajes/disponibilidad?ciudad=Bucaramanga&fechaEntrada=2026-11-10&fechaSalida=2026-11-12&huespedes=2
```

### Respuesta exitosa — HTTP 200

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

### Sin coincidencias — HTTP 200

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

### Errores

| Código | Cuándo | Mensaje |
|---|---|---|
| 400 | Fecha con formato inválido o campo ausente | `Solicitud inválida: revise los campos obligatorios y sus tipos` |
| 400 | Salida no posterior a la entrada | `La salida debe ser posterior a la entrada` |
| 400 | Huéspedes no positivos | `Solicitud inválida: revise los campos obligatorios y sus tipos` |
| 503 | Base de datos no disponible | `Servicio temporalmente no disponible. Intente nuevamente más tarde.` |
| 500 | Error inesperado | `Ocurrió un error inesperado. Intente nuevamente más tarde.` |

## Reglas de negocio

- El periodo se maneja como `[entrada, salida)`: si otro huésped sale el 10,
  se permite entrar el 10.
- Solo se devuelven unidades activas y publicadas, cuyo hospedaje también esté
  activo y publicado.
- La capacidad de la unidad debe ser mayor o igual al número de huéspedes.
- Bloquean la unidad las reservas `CONFIRMADA` y las `PENDIENTE_DE_PAGO` cuya
  retención aún no vence. Las retenciones vencidas se ignoran sin modificar
  su estado (la consulta es de solo lectura).
- El total estimado se calcula con `precio_noche` de la base de datos:
  `precioNoche × noches`.
- La disponibilidad consultada se vuelve a verificar al crear la reserva
  (HU-005), para evitar condiciones de carrera.

## Decisiones

1. **Endpoint público.** La historia habla de visitante o cliente, así que no
   exige token.
2. **`ciudad` opcional.** Si se omite, se buscan todas las ciudades; si se
   envía, el filtro no distingue mayúsculas/minúsculas.
3. **Fechas históricas.** La regla de "entrada no pasada" está implementada en
   el dominio, pero se controla con `VALIDAR_ENTRADA_NO_PASADA` (por defecto
   `false`) para que el ejemplo de la historia con fechas de noviembre de 2026
   siga funcionando. En producción se recomienda `true`.
4. **Datos demo.** La unidad 51 pertenece a *Hotel del Parque* (Bucaramanga) y
   las unidades 52/53 a *Cabañas del Río* (Floridablanca), de modo que el
   ejemplo de la historia devuelve exactamente una coincidencia.

## Pruebas

```bash
pytest -q
```

Resultado esperado: **28 pruebas aprobadas** (17 previas + 11 de HU-004).

| Caso | Prueba |
|---|---|
| Éxito y contrato | `test_disponibilidad_exitosa_contrato` |
| Sin coincidencias | `test_sin_coincidencias_devuelve_lista_vacia` |
| Ciudad sin distinguir mayúsculas | `test_ciudad_es_case_insensitive` |
| Filtro por capacidad | `test_filtra_por_capacidad` |
| Formato de fecha inválido | `test_fecha_con_formato_invalido_devuelve_400` |
| Periodo inválido | `test_salida_no_posterior_a_entrada_devuelve_400` |
| Huéspedes no positivos | `test_huespedes_no_positivo_devuelve_400` |
| Reserva vigente bloquea | `test_reserva_vigente_bloquea_la_unidad` |
| Entrada el día de salida | `test_entrada_el_dia_de_salida_es_disponible` |
| Retención vencida no bloquea | `test_retencion_vencida_no_bloquea` |
| Unidad no publicada | `test_unidad_no_publicada_no_aparece` |

## Probar con curl

```bash
curl "http://127.0.0.1:8000/api/v1/hospedajes/disponibilidad?ciudad=Bucaramanga&fechaEntrada=2026-11-10&fechaSalida=2026-11-12&huespedes=2"
```

## Colección Postman

`docs/postman/HU-004-Disponibilidad.postman_collection.json`
