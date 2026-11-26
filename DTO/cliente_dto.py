class ClienteDTO:
    def __init__(
        self,
        id_cliente=None,
        nombre=None,
        email=None,
        ciudad=None,
    ):
        self.id_cliente = id_cliente
        self.nombre = nombre
        self.email = email
        self.ciudad = ciudad
