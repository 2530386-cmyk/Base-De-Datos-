from Con.conexion import obtener_conexion
from DTO.producto_dto import ProductoDTO


class ProductoDAO:
    def __init__(self):
        self.lectura = obtener_conexion("lectura")
        self.escritura = obtener_conexion("escritura")

    def _a_dto(self, f):
        return ProductoDTO(
            f["ID_Producto"],
            f["Nombre_Producto"],
            f["Precio_Producto"],
            f["ID_Categoria"],
        )

    def crear(self, dto):
        cur = self.escritura.cursor()
        try:
            cur.execute(
                "insert into Productos "
                "(Nombre_Producto, Precio_Producto, "
                "ID_Categoria) "
                "values (%s, %s, %s)",
                (dto.nombre, dto.precio, dto.id_categoria),
            )
            dto.id_producto = cur.lastrowid
            return dto
        finally:
            cur.close()

    def leer_todos(self):
        cur = self.lectura.cursor(dictionary=True)
        try:
            cur.execute(
                "select ID_Producto, Nombre_Producto, "
                "Precio_Producto, ID_Categoria "
                "from Productos order by ID_Producto"
            )
            return [self._a_dto(f) for f in cur.fetchall()]
        finally:
            cur.close()

    def leer_por_id(self, id_):
        cur = self.lectura.cursor(dictionary=True)
        try:
            cur.execute(
                "select ID_Producto, Nombre_Producto, "
                "Precio_Producto, ID_Categoria "
                "from Productos where ID_Producto=%s",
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
                "update Productos "
                "set Nombre_Producto=%s, Precio_Producto=%s, "
                "ID_Categoria=%s "
                "where ID_Producto=%s",
                (dto.nombre, dto.precio, dto.id_categoria, dto.id_producto),
            )
            return cur.rowcount
        finally:
            cur.close()

    def eliminar(self, id_):
        cur = self.escritura.cursor()
        try:
            cur.execute(
                "delete from Productos where ID_Producto=%s",
                (id_,),
            )
            return cur.rowcount
        finally:
            cur.close()
