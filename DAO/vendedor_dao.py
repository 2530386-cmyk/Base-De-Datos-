from Con.conexion import obtener_conexion
from DTO.vendedor_dto import VendedorDTO


class VendedorDAO:
    def __init__(self):
        self.lectura = obtener_conexion("lectura")
        self.escritura = obtener_conexion("escritura")

    def _a_dto(self, f):
        return VendedorDTO(
            f["ID_Vendedor"],
            f["Nombre_Vendedor"],
        )

    def crear(self, dto):
        cur = self.escritura.cursor()
        try:
            cur.execute(
                "insert into Vendedor "
                "(Nombre_Vendedor) "
                "values (%s)",
                (dto.nombre,),
            )
            dto.id_vendedor = cur.lastrowid
            return dto
        finally:
            cur.close()

    def leer_todos(self):
        cur = self.lectura.cursor(dictionary=True)
        try:
            cur.execute(
                "select ID_Vendedor, Nombre_Vendedor "
                "from Vendedor order by ID_Vendedor"
            )
            return [self._a_dto(f) for f in cur.fetchall()]
        finally:
            cur.close()

    def leer_por_id(self, id_):
        cur = self.lectura.cursor(dictionary=True)
        try:
            cur.execute(
                "select ID_Vendedor, Nombre_Vendedor "
                "from Vendedor where ID_Vendedor=%s",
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
                "update Vendedor "
                "set Nombre_Vendedor=%s "
                "where ID_Vendedor=%s",
                (dto.nombre, dto.id_vendedor),
            )
            return cur.rowcount
        finally:
            cur.close()

    def eliminar(self, id_):
        cur = self.escritura.cursor()
        try:
            cur.execute(
                "delete from Vendedor where ID_Vendedor=%s",
                (id_,),
            )
            return cur.rowcount
        finally:
            cur.close()
