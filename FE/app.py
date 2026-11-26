import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk
from datetime import date
from tkinter import ttk, messagebox

import mysql.connector

from DAO.categoria_dao import CategoriaDAO
from DAO.producto_dao import ProductoDAO
from DAO.cliente_dao import ClienteDAO
from DAO.vendedor_dao import VendedorDAO
from DAO.venta_dao import VentaDAO
from DAO.detalle_venta_dao import DetalleVentaDAO
from DTO.categoria_dto import CategoriaDTO
from DTO.producto_dto import ProductoDTO
from DTO.cliente_dto import ClienteDTO
from DTO.vendedor_dto import VendedorDTO
from FE import validaciones as val
from FE.ventas_vista import VentasVista


class Vista(ttk.Frame):
    def __init__(self, padre, datos):
        super().__init__(padre)
        self.dao = datos["dao"]
        self.dto_cls = datos["dto"]
        self.id_attr = datos["id"]
        self.singular = datos["singular"]
        self.campos = datos["campos"]
        self.limites = datos.get("limites", {})
        self.listas = datos.get("listas", {})
        self.opciones = {}
        self.entradas = {}
        self.id_actual = None
        self.armar_formulario()
        self.armar_tabla()
        self.limpiar()

    def armar_formulario(self):
        marco = ttk.LabelFrame(self, text="Datos")
        marco.pack(fill="x", padx=10, pady=10)
        for fila, campo in enumerate(self.campos):
            etiqueta, attr, tipo, requerido = campo
            ttk.Label(marco, text=etiqueta).grid(
                row=fila, column=0, padx=6, pady=4, sticky="w"
            )
            if tipo == "lista":
                entrada = ttk.Combobox(marco, state="readonly", width=37)
            else:
                entrada = ttk.Entry(marco, width=40)
            entrada.grid(row=fila, column=1, padx=6, pady=4, sticky="w")
            self.entradas[attr] = entrada
        botones = ttk.Frame(marco)
        botones.grid(row=len(self.campos), column=0, columnspan=2, pady=6)
        acciones = [
            ("Agregar", self.agregar),
            ("Actualizar", self.actualizar),
            ("Eliminar", self.eliminar),
            ("Limpiar", self.limpiar),
        ]
        for texto, comando in acciones:
            ttk.Button(botones, text=texto, command=comando).pack(
                side="left", padx=4
            )

    def armar_tabla(self):
        columnas = ["ID"] + [c[0] for c in self.campos]
        self.tabla = ttk.Treeview(
            self, columns=columnas, show="headings", height=10
        )
        for columna in columnas:
            self.tabla.heading(columna, text=columna)
            ancho = 60 if columna == "ID" else 140
            self.tabla.column(columna, width=ancho)
        self.tabla.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar)

    def cargar_listas(self):
        for attr, (dao, id_attr, texto) in self.listas.items():
            self.opciones[attr] = {}
            for dto in dao.leer_todos():
                self.opciones[attr][getattr(dto, id_attr)] = texto(dto)
            valores = []
            for i, nombre in self.opciones[attr].items():
                valores.append(f"{i} - {nombre}")
            self.entradas[attr]["values"] = valores

    def refrescar(self):
        try:
            self.cargar_listas()
            self.tabla.delete(*self.tabla.get_children())
            for dto in self.dao.leer_todos():
                fila = [getattr(dto, self.id_attr)]
                for etiqueta, attr, tipo, requerido in self.campos:
                    valor = getattr(dto, attr)
                    if tipo == "lista":
                        valor = self.opciones[attr].get(valor, valor)
                    fila.append(valor)
                self.tabla.insert("", "end", values=fila)
        except mysql.connector.Error as e:
            self.mostrar_error(e)

    def obtener_valores(self):
        valores = []
        for etiqueta, attr, tipo, requerido in self.campos:
            crudo = self.entradas[attr].get()
            if tipo == "texto":
                maximo = self.limites.get(attr, 100)
                valores.append(val.texto(crudo, etiqueta, requerido, maximo))
            elif tipo == "decimal":
                valores.append(val.decimal(crudo, etiqueta))
            elif tipo == "entero":
                valores.append(val.entero(crudo, etiqueta))
            elif tipo == "email":
                valores.append(val.email(crudo, etiqueta, requerido))
            elif tipo == "fecha":
                valores.append(val.fecha(crudo, etiqueta))
            elif tipo == "lista":
                valores.append(val.lista(crudo, etiqueta))
        return valores

    def limpiar(self):
        self.id_actual = None
        for etiqueta, attr, tipo, requerido in self.campos:
            entrada = self.entradas[attr]
            if tipo == "lista":
                entrada.set("")
            else:
                entrada.delete(0, "end")
            if tipo == "fecha":
                entrada.insert(0, date.today().isoformat())
        self.tabla.selection_remove(self.tabla.selection())

    def seleccionar(self, evento):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        id_ = int(self.tabla.item(seleccion[0])["values"][0])
        try:
            dto = self.dao.leer_por_id(id_)
        except mysql.connector.Error as e:
            self.mostrar_error(e)
            return
        if dto is None:
            return
        self.id_actual = id_
        for etiqueta, attr, tipo, requerido in self.campos:
            valor = getattr(dto, attr)
            entrada = self.entradas[attr]
            if tipo == "lista":
                nombre = self.opciones[attr].get(valor, "")
                entrada.set(f"{valor} - {nombre}")
            else:
                entrada.delete(0, "end")
                if valor is not None:
                    entrada.insert(0, str(valor))

    def agregar(self):
        try:
            dto = self.dto_cls(None, *self.obtener_valores())
            dto = self.dao.crear(dto)
            nuevo_id = getattr(dto, self.id_attr)
            messagebox.showinfo(
                "Listo", f"Se agregó {self.singular} con el ID {nuevo_id}"
            )
            self.limpiar()
            self.refrescar()
        except ValueError as e:
            messagebox.showwarning("Revisa los datos", str(e))
        except mysql.connector.Error as e:
            self.mostrar_error(e)

    def actualizar(self):
        if self.id_actual is None:
            messagebox.showwarning(
                "Falta elegir", "Selecciona un registro de la tabla"
            )
            return
        try:
            dto = self.dto_cls(self.id_actual, *self.obtener_valores())
            self.dao.actualizar(dto)
            messagebox.showinfo(
                "Listo",
                f"Se actualizó {self.singular} con el ID {self.id_actual}",
            )
            self.limpiar()
            self.refrescar()
        except ValueError as e:
            messagebox.showwarning("Revisa los datos", str(e))
        except mysql.connector.Error as e:
            self.mostrar_error(e)

    def eliminar(self):
        if self.id_actual is None:
            messagebox.showwarning(
                "Falta elegir", "Selecciona un registro de la tabla"
            )
            return
        pregunta = f"¿Eliminar {self.singular} con el ID {self.id_actual}?"
        if not messagebox.askyesno("Confirmar", pregunta):
            return
        try:
            self.dao.eliminar(self.id_actual)
            messagebox.showinfo(
                "Listo",
                f"Se eliminó {self.singular} con el ID {self.id_actual}",
            )
            self.limpiar()
            self.refrescar()
        except mysql.connector.Error as e:
            self.mostrar_error(e)

    def mostrar_error(self, e):
        if e.errno == 1451:
            mensaje = (
                "No se puede eliminar porque tiene registros relacionados"
            )
        elif e.errno == 1452:
            mensaje = "Alguno de los datos elegidos ya no existe"
        elif e.errno in (1142, 1044, 1045):
            mensaje = "Tu usuario no tiene permiso para esta operación"
        else:
            mensaje = f"Error de base de datos: {e}"
        messagebox.showerror("Error", mensaje)


def armar_vistas(categorias, productos, clientes, vendedores):
    return [
        ("Categorías", {
            "dao": categorias, "dto": CategoriaDTO, "id": "id_categoria",
            "singular": "la categoría",
            "limites": {"nombre": 50},
            "campos": [
                ("Nombre", "nombre", "texto", True),
                ("Descripción", "descripcion", "texto", False),
            ],
        }),
        ("Productos", {
            "dao": productos, "dto": ProductoDTO, "id": "id_producto",
            "singular": "el producto",
            "listas": {
                "id_categoria": (categorias, "id_categoria", lambda c: c.nombre),
            },
            "campos": [
                ("Nombre", "nombre", "texto", True),
                ("Precio", "precio", "decimal", True),
                ("Categoría", "id_categoria", "lista", True),
            ],
        }),
        ("Clientes", {
            "dao": clientes, "dto": ClienteDTO, "id": "id_cliente",
            "singular": "el cliente",
            "campos": [
                ("Nombre", "nombre", "texto", True),
                ("Email", "email", "email", True),
                ("Ciudad", "ciudad", "texto", True),
            ],
        }),
        ("Vendedores", {
            "dao": vendedores, "dto": VendedorDTO, "id": "id_vendedor",
            "singular": "el vendedor",
            "campos": [("Nombre", "nombre", "texto", True)],
        }),
    ]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Tienda")
        self.geometry("1180x720")
        barra = ttk.Frame(self)
        barra.pack(fill="x")
        contenedor = ttk.Frame(self)
        contenedor.pack(fill="both", expand=True)
        contenedor.rowconfigure(0, weight=1)
        contenedor.columnconfigure(0, weight=1)
        categorias = CategoriaDAO()
        productos = ProductoDAO()
        clientes = ClienteDAO()
        vendedores = VendedorDAO()
        self.vistas = {}
        for nombre, datos in armar_vistas(categorias, productos, clientes, vendedores):
            vista = Vista(contenedor, datos)
            vista.grid(row=0, column=0, sticky="nsew")
            self.vistas[nombre] = vista
            ttk.Button(
                barra, text=nombre, command=lambda n=nombre: self.mostrar(n)
            ).pack(side="left", padx=4, pady=4)
        vista = VentasVista(
            contenedor, clientes, vendedores, productos,
            VentaDAO(), DetalleVentaDAO(),
        )
        vista.grid(row=0, column=0, sticky="nsew")
        self.vistas["Ventas"] = vista
        ttk.Button(
            barra, text="Ventas", command=lambda: self.mostrar("Ventas")
        ).pack(side="left", padx=4, pady=4)
        self.mostrar("Categorías")

    def mostrar(self, nombre):
        vista = self.vistas[nombre]
        vista.refrescar()
        vista.tkraise()


if __name__ == "__main__":
    try:
        App().mainloop()
    except (mysql.connector.Error, ValueError) as e:
        raiz = tk.Tk()
        raiz.withdraw()
        messagebox.showerror("Error", f"No se pudo conectar a la base de datos: {e}")
