from Con.conexion import obtener_conexion
from DTO.categoria_dto import CategoriaDTO


class CategoriaDAO:
    def __init__(self):
        self.lectura = obtener_conexion("lectura")
        self.escritura = obtener_conexion("escritura")

    def _a_dto(self, f):
        return CategoriaDTO(
            f["id_categoria"],
            f["nombre"],
            f["descripcion"],
        )

    def crear(self, dto):
        cur = self.escritura.cursor()
        try:
            cur.execute(
                "insert into categoria_productos "
                "(nombre, descripcion) "
                "values (%s, %s)",
                (dto.nombre, dto.descripcion),
            )
            dto.id_categoria = cur.lastrowid
            return dto
        finally:
            cur.close()

    def leer_todos(self):
        cur = self.lectura.cursor(dictionary=True)
        try:
            cur.execute(
                "select id_categoria, nombre, descripcion "
                "from categoria_productos order by id_categoria"
            )
            return [self._a_dto(f) for f in cur.fetchall()]
        finally:
            cur.close()

    def leer_por_id(self, id_):
        cur = self.lectura.cursor(dictionary=True)
        try:
            cur.execute(
                "select id_categoria, nombre, descripcion "
                "from categoria_productos where id_categoria=%s",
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
                "update categoria_productos "
                "set nombre=%s, descripcion=%s "
                "where id_categoria=%s",
                (dto.nombre, dto.descripcion, dto.id_categoria),
            )
            return cur.rowcount
        finally:
            cur.close()

    def eliminar(self, id_):
        cur = self.escritura.cursor()
        try:
            cur.execute(
                "delete from categoria_productos where id_categoria=%s",
                (id_,),
            )
            return cur.rowcount
        finally:
            cur.close()
