from Con.conexion import obtener_conexion
from DTO.cliente_dto import ClienteDTO


class ClienteDAO:
    def __init__(self):
        self.lectura = obtener_conexion("lectura")
        self.escritura = obtener_conexion("escritura")

    def _a_dto(self, f):
        return ClienteDTO(
            f["ID_Cliente"],
            f["Nombre_Cliente"],
            f["Email"],
            f["Ciudad"],
        )

    def crear(self, dto):
        cur = self.escritura.cursor()
        try:
            cur.execute(
                "insert into Cliente "
                "(Nombre_Cliente, Email, Ciudad) "
                "values (%s, %s, %s)",
                (dto.nombre, dto.email, dto.ciudad),
            )
            dto.id_cliente = cur.lastrowid
            return dto
        finally:
            cur.close()

    def leer_todos(self):
        cur = self.lectura.cursor(dictionary=True)
        try:
            cur.execute(
                "select ID_Cliente, Nombre_Cliente, Email, "
                "Ciudad "
                "from Cliente order by ID_Cliente"
            )
            return [self._a_dto(f) for f in cur.fetchall()]
        finally:
            cur.close()

    def leer_por_id(self, id_):
        cur = self.lectura.cursor(dictionary=True)
        try:
            cur.execute(
                "select ID_Cliente, Nombre_Cliente, Email, "
                "Ciudad "
                "from Cliente where ID_Cliente=%s",
                (id_,),
            )
            f = cur.fetchone()
            if f:
                return self._a_dto(f)
            return None
        finally:
            cur.close()

    def actualizar(self, dto):
        cur = self.escritura.cursor()
        try:
            cur.execute(
                "update Cliente "
                "set Nombre_Cliente=%s, Email=%s, Ciudad=%s "
                "where ID_Cliente=%s",
                (dto.nombre, dto.email, dto.ciudad, dto.id_cliente),
            )
            return cur.rowcount
        finally:
            cur.close()

    def eliminar(self, id_):
        cur = self.escritura.cursor()
        try:
            cur.execute(
                "delete from Cliente where ID_Cliente=%s",
                (id_,),
            )
            return cur.rowcount
        finally:
            cur.close()
