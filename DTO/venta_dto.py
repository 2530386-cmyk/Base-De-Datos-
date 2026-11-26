class VentaDTO:
    def __init__(
        self,
        id_venta=None,
        id_cliente=None,
        id_vendedor=None,
        fecha=None,
        total=None,
    ):
        self.id_venta = id_venta
        self.id_cliente = id_cliente
        self.id_vendedor = id_vendedor
        self.fecha = fecha
        self.total = total
