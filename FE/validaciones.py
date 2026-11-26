import re
from datetime import datetime


def texto(valor, nombre, requerido=True, maximo=100):
    valor = valor.strip()
    if requerido and not valor:
        raise ValueError(f"{nombre} es obligatorio")
    if len(valor) > maximo:
        raise ValueError(f"{nombre} no puede pasar de {maximo} caracteres")
    return valor


def decimal(valor, nombre):
    try:
        numero = float(valor.strip().replace(",", "."))
    except ValueError:
        raise ValueError(f"{nombre} debe ser un número")
    if numero <= 0:
        raise ValueError(f"{nombre} debe ser mayor a cero")
    return round(numero, 2)


def entero(valor, nombre):
    try:
        numero = int(valor.strip())
    except ValueError:
        raise ValueError(f"{nombre} debe ser un número entero")
    if numero <= 0:
        raise ValueError(f"{nombre} debe ser mayor a cero")
    return numero


def email(valor, nombre, requerido=False):
    valor = texto(valor, nombre, requerido)
    if valor and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", valor):
        raise ValueError(f"{nombre} no tiene un formato válido")
    return valor


def fecha(valor, nombre):
    valor = valor.strip()
    try:
        datetime.strptime(valor, "%Y-%m-%d")
    except ValueError:
        raise ValueError(f"{nombre} debe tener el formato año-mes-día")
    return valor


def lista(valor, nombre):
    if not valor:
        raise ValueError(f"Elige una opción en {nombre}")
    return int(valor.split(" - ")[0])


def porcentaje(valor, nombre):
    valor = valor.strip().replace(",", ".")
    if not valor:
        return 0.0
    try:
        numero = float(valor)
    except ValueError:
        raise ValueError(f"{nombre} debe ser un número")
    if numero < 0 or numero > 100:
        raise ValueError(f"{nombre} debe estar entre 0 y 100")
    return round(numero, 2)
