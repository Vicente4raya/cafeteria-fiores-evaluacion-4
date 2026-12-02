"""
Reglas de negocio de los pedidos (heredadas de la Evaluación N°3).
Están juntas aquí para que sea fácil encontrarlas y cambiarlas.
"""
from datetime import datetime, time, timedelta

from django.utils import timezone

MAX_UNIDADES = 10                  # máximo de unidades en total por pedido
HORA_APERTURA = time(8, 0)         # 08:00
HORA_CIERRE = time(18, 0)          # 18:00
ANTICIPACION = timedelta(minutes=20)


def ahora():
    """Hora local actual. Está en una función para poder simularla en las pruebas."""
    return timezone.localtime()


def error_hora_retiro(hora):
    """Devuelve el mensaje de error si la hora de retiro no es válida, o None si está bien."""
    if not HORA_APERTURA <= hora <= HORA_CIERRE:
        return "La hora de retiro debe estar entre las 08:00 y las 18:00."
    momento_actual = ahora()
    retiro = timezone.make_aware(datetime.combine(momento_actual.date(), hora))
    if retiro < momento_actual + ANTICIPACION:
        minimo = (momento_actual + ANTICIPACION).strftime("%H:%M")
        return f"La hora de retiro debe ser con al menos 20 minutos de anticipación (desde las {minimo})."
    return None
