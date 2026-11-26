class ProductoDTO:
    def __init__(
        self,
        id_producto=None,
        nombre=None,
        precio=None,
        id_categoria=None,
    ):
        self.id_producto = id_producto
        self.nombre = nombre
        self.precio = precio
        self.id_categoria = id_categoria
