from Con.conexion import obtener_conexion
from DTO.venta_dto import VentaDTO


class VentaDAO:
    def __init__(self):
        self.lectura = obtener_conexion("lectura")
        self.escritura = obtener_conexion("escritura")

    def _a_dto(self, f):
        return VentaDTO(
            f["ID_Venta"],
            f["ID_Cliente"],
            f["ID_Vendedor"],
            f["Fecha_Venta"],
            f["Total_Venta"],
        )

    def crear(self, dto):
        cur = self.escritura.cursor()
        try:
            cur.execute(
                "insert into Ventas "
                "(ID_Cliente, ID_Vendedor, Fecha_Venta, "
                "Total_Venta) "
                "values (%s, %s, %s, %s)",
                (dto.id_cliente, dto.id_vendedor, dto.fecha, dto.total),
            )
            dto.id_venta = cur.lastrowid
            return dto
        finally:
            cur.close()

    def leer_todos(self):
        cur = self.lectura.cursor(dictionary=True)
        try:
            cur.execute(
                "select ID_Venta, ID_Cliente, ID_Vendedor, "
                "Fecha_Venta, Total_Venta "
                "from Ventas order by ID_Venta"
            )
            return [self._a_dto(f) for f in cur.fetchall()]
        finally:
            cur.close()

    def leer_por_id(self, id_):
        cur = self.lectura.cursor(dictionary=True)
        try:
            cur.execute(
                "select ID_Venta, ID_Cliente, ID_Vendedor, "
                "Fecha_Venta, Total_Venta "
                "from Ventas where ID_Venta=%s",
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
                "update Ventas "
                "set ID_Cliente=%s, ID_Vendedor=%s, "
                "Fecha_Venta=%s, Total_Venta=%s "
                "where ID_Venta=%s",
                (dto.id_cliente, dto.id_vendedor, dto.fecha, dto.total, dto.id_venta),
            )
            return cur.rowcount
        finally:
            cur.close()

    def eliminar(self, id_):
        cur = self.escritura.cursor()
        try:
            cur.execute(
                "delete from Ventas where ID_Venta=%s",
                (id_,),
            )
            return cur.rowcount
        finally:
            cur.close()
