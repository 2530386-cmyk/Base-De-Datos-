from Con.conexion import obtener_conexion
from DTO.detalle_venta_dto import DetalleVentaDTO


class DetalleVentaDAO:
    def __init__(self):
        self.lectura = obtener_conexion("lectura")
        self.escritura = obtener_conexion("escritura")

    def _a_dto(self, f):
        return DetalleVentaDTO(
            f["ID_Detalle"],
            f["ID_Venta"],
            f["ID_Producto"],
            f["Cantidad"],
            f["Precio_Venta"],
            f["Descuento"],
        )

    def crear(self, dto):
        cur = self.escritura.cursor()
        try:
            cur.execute(
                "insert into Detalle_Ventas "
                "(ID_Venta, ID_Producto, Cantidad, "
                "Precio_Venta, Descuento) "
                "values (%s, %s, %s, %s, %s)",
                (dto.id_venta, dto.id_producto, dto.cantidad, dto.precio, dto.descuento),
            )
            dto.id_detalle = cur.lastrowid
            return dto
        finally:
            cur.close()

    def crear_varios(self, lista):
        cur = self.escritura.cursor()
        try:
            valores = [
                (d.id_venta, d.id_producto, d.cantidad, d.precio, d.descuento)
                for d in lista
            ]
            cur.executemany(
                "insert into Detalle_Ventas "
                "(ID_Venta, ID_Producto, Cantidad, "
                "Precio_Venta, Descuento) "
                "values (%s, %s, %s, %s, %s)",
                valores,
            )
            return lista
        finally:
            cur.close()

    def leer_todos(self):
        cur = self.lectura.cursor(dictionary=True)
        try:
            cur.execute(
                "select ID_Detalle, ID_Venta, ID_Producto, "
                "Cantidad, Precio_Venta, Descuento "
                "from Detalle_Ventas order by ID_Detalle"
            )
            return [self._a_dto(f) for f in cur.fetchall()]
        finally:
            cur.close()

    def leer_por_venta(self, id_venta):
        cur = self.lectura.cursor(dictionary=True)
        try:
            cur.execute(
                "select ID_Detalle, ID_Venta, ID_Producto, "
                "Cantidad, Precio_Venta, Descuento "
                "from Detalle_Ventas where ID_Venta=%s order by ID_Detalle",
                (id_venta,),
            )
            return [self._a_dto(f) for f in cur.fetchall()]
        finally:
            cur.close()

    def leer_por_id(self, id_):
        cur = self.lectura.cursor(dictionary=True)
        try:
            cur.execute(
                "select ID_Detalle, ID_Venta, ID_Producto, "
                "Cantidad, Precio_Venta, Descuento "
                "from Detalle_Ventas where ID_Detalle=%s",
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
                "update Detalle_Ventas "
                "set ID_Venta=%s, ID_Producto=%s, Cantidad=%s, "
                "Precio_Venta=%s, Descuento=%s "
                "where ID_Detalle=%s",
                (dto.id_venta, dto.id_producto, dto.cantidad, dto.precio, dto.descuento, dto.id_detalle),
            )
            return cur.rowcount
        finally:
            cur.close()

    def eliminar(self, id_):
        cur = self.escritura.cursor()
        try:
            cur.execute(
                "delete from Detalle_Ventas where ID_Detalle=%s",
                (id_,),
            )
            return cur.rowcount
        finally:
            cur.close()

    def eliminar_por_venta(self, id_venta):
        cur = self.escritura.cursor()
        try:
            cur.execute(
                "delete from Detalle_Ventas where ID_Venta=%s",
                (id_venta,),
            )
            return cur.rowcount
        finally:
            cur.close()
