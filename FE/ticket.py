from datetime import date
from decimal import Decimal, ROUND_HALF_UP
import textwrap

ANCHO = 44


def dinero(valor):
    return Decimal(valor).quantize(Decimal("0.01"), ROUND_HALF_UP)


def importe(cantidad, precio, descuento):
    bruto = Decimal(cantidad) * Decimal(precio)
    neto = bruto * (Decimal(100) - Decimal(descuento)) / Decimal(100)
    return dinero(neto)


def _renglon(cant, desc, unit, total):
    return f"{cant:<4} {desc:<13} {unit:^12} {total:>12}"


def _formato_fecha(fecha):
    if isinstance(fecha, date):
        return fecha.strftime("%d-%m-%Y")
    if isinstance(fecha, str):
        try:
            return date.fromisoformat(fecha.strip()).strftime("%d-%m-%Y")
        except ValueError:
            return fecha.strip()
    return ""


def armar_ticket(id_venta, fecha, cliente, vendedor, lineas, total):
    folio = "TICKET DE VENTA" if id_venta is None else f"VENTA No. {int(id_venta):04d}"
    raya = "-" * ANCHO
    salida = [
        "TIENDA EQUIPO 3".center(ANCHO),
        "Universidad Politécnica de Victoria".center(ANCHO),
        raya,
        folio.center(ANCHO),
        raya,
        f"Fecha   : {_formato_fecha(fecha)}",
        f"Cliente : {cliente or '-'}",
        f"Vendedor: {vendedor or '-'}",
        raya,
        _renglon("CANT", "DESCRIPCION", "P. UNITARIO", "TOTAL"),
        raya,
    ]
    piezas = 0
    subtotal = Decimal(0)
    for cantidad, descripcion, precio, descuento in lineas:
        piezas += int(cantidad)
        bruto = dinero(Decimal(cantidad) * Decimal(precio))
        subtotal += bruto
        partes = textwrap.wrap(descripcion, 13) or [""]
        salida.append(_renglon(str(cantidad), partes[0], f"${dinero(precio):,}", f"${bruto:,}"))
        for resto in partes[1:]:
            salida.append(_renglon("", resto, "", ""))
        if Decimal(descuento) > 0:
            rebaja = bruto - importe(cantidad, precio, descuento)
            etiqueta = f"Desc {Decimal(descuento).normalize():f}%"
            salida.append(_renglon("", etiqueta, "", f"-${rebaja:,}"))
    salida.append(raya)
    salida.append(f"ARTICULOS: {piezas}")
    ahorro = subtotal - dinero(total)
    salida.append(f"SUBTOTAL ${dinero(subtotal):,}".rjust(ANCHO))
    if ahorro > 0:
        salida.append(f"DESCUENTO -${ahorro:,}".rjust(ANCHO))
    salida.append(f"TOTAL ${dinero(total):,}".rjust(ANCHO))
    salida.append(raya)
    salida.append("GRACIAS POR SU COMPRA".center(ANCHO))
    return "\n".join(salida)
