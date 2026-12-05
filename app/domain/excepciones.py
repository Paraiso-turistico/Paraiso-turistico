"""Excepciones de negocio de reservas de hospedaje.

El servicio las lanza y el router las convierte en códigos HTTP.
Así el servicio no depende de FastAPI.
"""


class PeriodoInvalidoError(Exception):
    pass


class UnidadNoEncontradaError(Exception):
    pass


class CapacidadExcedidaError(Exception):
    pass


class UnidadNoDisponibleError(Exception):
    pass
