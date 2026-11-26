import tkinter as tk
from datetime import date
from decimal import Decimal
from tkinter import ttk, messagebox

import mysql.connector

from DTO.venta_dto import VentaDTO
from DTO.detalle_venta_dto import DetalleVentaDTO
from FE import validaciones as val
from FE import ticket


class VentasVista(ttk.Frame):
    def __init__(self, padre, clientes, vendedores, productos, ventas, detalles):
        super().__init__(padre)
        self.clientes = clientes
        self.vendedores = vendedores
        self.productos = productos
        self.ventas = ventas
        self.detalles = detalles
        self.nombres_clientes = {}
        self.nombres_vendedores = {}
        self.catalogo = {}
        self.lineas = []
        self.total = Decimal("0.00")
        self.columnconfigure(0, weight=3)
        self.columnconfigure(1, weight=2)
        self.rowconfigure(0, weight=1)
        izquierda = ttk.Frame(self)
        izquierda.grid(row=0, column=0, sticky="nsew")
        derecha = ttk.Frame(self)
        derecha.grid(row=0, column=1, sticky="nsew")
        self.armar_encabezado(izquierda)
        self.armar_renglones(izquierda)
        self.armar_guardadas(izquierda)
        self.armar_panel_ticket(derecha)
        self.limpiar()

    def armar_encabezado(self, padre):
        marco = ttk.LabelFrame(padre, text="Venta")
        marco.pack(fill="x", padx=10, pady=(10, 4))
        ttk.Label(marco, text="Cliente").grid(row=0, column=0, padx=6, pady=3, sticky="w")
        self.cliente = ttk.Combobox(marco, state="readonly", width=24)
        self.cliente.grid(row=0, column=1, padx=6, pady=3, sticky="w")
        self.cliente.bind("<<ComboboxSelected>>", lambda e: self.actualizar_ticket_borrador())
        ttk.Label(marco, text="Vendedor").grid(row=0, column=2, padx=6, pady=3, sticky="w")
        self.vendedor = ttk.Combobox(marco, state="readonly", width=20)
        self.vendedor.grid(row=0, column=3, padx=6, pady=3, sticky="w")
        self.vendedor.bind("<<ComboboxSelected>>", lambda e: self.actualizar_ticket_borrador())
        ttk.Label(marco, text="Fecha").grid(row=0, column=4, padx=6, pady=3, sticky="w")
        self.fecha = ttk.Entry(marco, width=11)
        self.fecha.grid(row=0, column=5, padx=6, pady=3, sticky="w")
        self.fecha.bind("<FocusOut>", lambda e: self.actualizar_ticket_borrador())

    def armar_renglones(self, padre):
        marco = ttk.LabelFrame(padre, text="Detalle de la venta")
        marco.pack(fill="x", padx=10, pady=4)
        barra = ttk.Frame(marco)
        barra.pack(fill="x", padx=6, pady=4)
        ttk.Label(barra, text="Cantidad").pack(side="left")
        self.cantidad = ttk.Entry(barra, width=5)
        self.cantidad.pack(side="left", padx=(4, 8))
        ttk.Label(barra, text="Artículo").pack(side="left")
        self.producto = ttk.Combobox(barra, state="readonly", width=24)
        self.producto.pack(side="left", padx=(4, 8))
        self.producto.bind("<<ComboboxSelected>>", self.mostrar_precio_articulo)
        self.etiqueta_precio = ttk.Label(barra, text="Precio: $0.00")
        self.etiqueta_precio.pack(side="left", padx=(0, 8))
        ttk.Label(barra, text="Desc %").pack(side="left")
        self.descuento = ttk.Entry(barra, width=5)
        self.descuento.pack(side="left", padx=(4, 8))
        ttk.Button(barra, text="Agregar artículo", command=self.agregar_linea).pack(side="left", padx=3)
        ttk.Button(barra, text="Quitar", command=self.quitar_linea).pack(side="left", padx=3)

        columnas = ["Cantidad", "Descripción", "Precio unitario", "Descuento %", "Total"]
        self.tabla_lineas = ttk.Treeview(marco, columns=columnas, show="headings", height=5)
        for c in columnas:
            self.tabla_lineas.heading(c, text=c)
            self.tabla_lineas.column(c, width=85 if c != "Descripción" else 220)
        self.tabla_lineas.pack(fill="x", padx=6, pady=4)

        pie = ttk.Frame(marco)
        pie.pack(fill="x", padx=6, pady=(0, 6))
        self.etiqueta_total = ttk.Label(pie, text="TOTAL $0.00", font=("Arial", 16, "bold"))
        self.etiqueta_total.pack(side="left")
        ttk.Button(pie, text="Limpiar", command=self.limpiar).pack(side="right", padx=4)
        ttk.Button(pie, text="Guardar venta y ver ticket", command=self.guardar).pack(side="right", padx=4)

    def armar_guardadas(self, padre):
        marco = ttk.LabelFrame(padre, text="Ventas guardadas")
        marco.pack(fill="both", expand=True, padx=10, pady=(4, 10))
        columnas = ["ID", "Fecha", "Cliente", "Vendedor", "Total"]
        self.tabla = ttk.Treeview(marco, columns=columnas, show="headings", height=5)
        for c in columnas:
            self.tabla.heading(c, text=c)
            self.tabla.column(c, width=55 if c == "ID" else 130)
        self.tabla.pack(fill="both", expand=True, padx=6, pady=4)
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar_venta)
        botones = ttk.Frame(marco)
        botones.pack(fill="x", padx=6, pady=(0, 6))
        ttk.Button(botones, text="Ver ticket", command=self.ver_ticket).pack(side="left", padx=4)
        ttk.Button(botones, text="Eliminar venta", command=self.eliminar).pack(side="left", padx=4)

    def armar_panel_ticket(self, padre):
        marco = ttk.LabelFrame(padre, text="Ticket")
        marco.pack(fill="both", expand=True, padx=(0, 10), pady=10)
        self.caja_ticket = tk.Text(
            marco, width=ticket.ANCHO, font=("Courier", 13),
            bg="white", fg="black", relief="flat", padx=12, pady=10,
        )
        self.caja_ticket.tag_configure("total", font=("Courier", 17, "bold"))
        self.caja_ticket.config(state="disabled")
        self.caja_ticket.pack(fill="both", expand=True, padx=6, pady=6)

    def _nombre_combo(self, combo):
        texto = combo.get()
        if " - " in texto:
            return texto.split(" - ", 1)[1]
        return texto

    def mostrar_en_panel(self, texto):
        self.caja_ticket.config(state="normal")
        self.caja_ticket.delete("1.0", "end")
        self.caja_ticket.insert("1.0", texto)
        for i, linea in enumerate(texto.split("\n"), start=1):
            if linea.strip().startswith("TOTAL $"):
                self.caja_ticket.tag_add("total", f"{i}.0", f"{i}.end")
        self.caja_ticket.config(state="disabled")

    def actualizar_ticket_borrador(self):
        lineas = [(l["cantidad"], l["descripcion"], l["precio"], l["descuento"]) for l in self.lineas]
        texto = ticket.armar_ticket(
            None,
            self.fecha.get(),
            self._nombre_combo(self.cliente),
            self._nombre_combo(self.vendedor),
            lineas,
            self.total,
        )
        self.mostrar_en_panel(texto)

    def mostrar_precio_articulo(self, evento=None):
        valor = self.producto.get()
        if not valor:
            self.etiqueta_precio.config(text="Precio: $0.00")
            return
        id_producto = int(valor.split(" - ")[0])
        producto = self.catalogo.get(id_producto)
        if producto is None:
            self.etiqueta_precio.config(text="Precio: $0.00")
            return
        self.etiqueta_precio.config(text=f"Precio: ${producto.precio:,.2f}")

    def refrescar(self):
        try:
            self.nombres_clientes = {c.id_cliente: c.nombre for c in self.clientes.leer_todos()}
            self.nombres_vendedores = {v.id_vendedor: v.nombre for v in self.vendedores.leer_todos()}
            self.catalogo = {p.id_producto: p for p in self.productos.leer_todos()}
            self.cliente["values"] = [f"{i} - {n}" for i, n in self.nombres_clientes.items()]
            self.vendedor["values"] = [f"{i} - {n}" for i, n in self.nombres_vendedores.items()]
            self.producto["values"] = [f"{i} - {p.nombre}" for i, p in self.catalogo.items()]
            self.tabla.delete(*self.tabla.get_children())
            for v in reversed(self.ventas.leer_todos()):
                self.tabla.insert("", "end", values=(
                    v.id_venta, v.fecha,
                    self.nombres_clientes.get(v.id_cliente, v.id_cliente),
                    self.nombres_vendedores.get(v.id_vendedor, v.id_vendedor),
                    f"{v.total:,.2f}",
                ))
        except mysql.connector.Error as e:
            self.mostrar_error(e)

    def limpiar(self):
        self.lineas = []
        self.cliente.set("")
        self.vendedor.set("")
        self.producto.set("")
        self.etiqueta_precio.config(text="Precio: $0.00")
        self.fecha.delete(0, "end")
        self.fecha.insert(0, date.today().isoformat())
        self.cantidad.delete(0, "end")
        self.cantidad.insert(0, "1")
        self.descuento.delete(0, "end")
        self.descuento.insert(0, "0")
        self.dibujar_lineas()

    def dibujar_lineas(self):
        self.tabla_lineas.delete(*self.tabla_lineas.get_children())
        total = Decimal(0)
        for l in self.lineas:
            parcial = ticket.importe(l["cantidad"], l["precio"], l["descuento"])
            total += parcial
            self.tabla_lineas.insert("", "end", values=(
                l["cantidad"], l["descripcion"], f"{l['precio']:,.2f}",
                f"{l['descuento']:g}", f"{parcial:,.2f}",
            ))
        self.total = ticket.dinero(total)
        self.etiqueta_total.config(text=f"TOTAL ${self.total:,.2f}")
        self.actualizar_ticket_borrador()

    def agregar_linea(self):
        try:
            id_producto = val.lista(self.producto.get(), "Artículo")
            cantidad = val.entero(self.cantidad.get(), "Cantidad")
            descuento = val.porcentaje(self.descuento.get(), "Descuento")
        except ValueError as e:
            messagebox.showwarning("Revisa los datos", str(e))
            return
        producto = self.catalogo.get(id_producto)
        if producto is None:
            messagebox.showwarning("Revisa los datos", "Ese artículo ya no existe")
            return
        for l in self.lineas:
            if l["id_producto"] == id_producto:
                l["cantidad"] += cantidad
                if descuento > 0:
                    l["descuento"] = descuento
                break
        else:
            self.lineas.append({
                "id_producto": id_producto, "descripcion": producto.nombre,
                "cantidad": cantidad, "precio": producto.precio, "descuento": descuento,
            })
        self.producto.set("")
        self.etiqueta_precio.config(text="Precio: $0.00")
        self.cantidad.delete(0, "end")
        self.cantidad.insert(0, "1")
        self.descuento.delete(0, "end")
        self.descuento.insert(0, "0")
        self.dibujar_lineas()

    def quitar_linea(self):
        seleccion = self.tabla_lineas.selection()
        if not seleccion:
            messagebox.showwarning("Falta elegir", "Selecciona un artículo del detalle")
            return
        del self.lineas[self.tabla_lineas.index(seleccion[0])]
        self.dibujar_lineas()

    def guardar(self):
        try:
            id_cliente = val.lista(self.cliente.get(), "Cliente")
            id_vendedor = val.lista(self.vendedor.get(), "Vendedor")
            fecha = val.fecha(self.fecha.get(), "Fecha")
            if not self.lineas:
                raise ValueError("Agrega al menos un artículo")
        except ValueError as e:
            messagebox.showwarning("Revisa los datos", str(e))
            return
        venta = None
        try:
            venta = self.ventas.crear(VentaDTO(None, id_cliente, id_vendedor, fecha, self.total))
            detalles = [
                DetalleVentaDTO(
                    None, venta.id_venta, l["id_producto"],
                    l["cantidad"], l["precio"], l["descuento"],
                )
                for l in self.lineas
            ]
            self.detalles.crear_varios(detalles)
            lineas = [(l["cantidad"], l["descripcion"], l["precio"], l["descuento"]) for l in self.lineas]
            texto = ticket.armar_ticket(
                venta.id_venta, fecha,
                self.nombres_clientes.get(id_cliente, id_cliente),
                self.nombres_vendedores.get(id_vendedor, id_vendedor),
                lineas, self.total,
            )
        except mysql.connector.Error as e:
            if venta is not None:
                try:
                    self.detalles.eliminar_por_venta(venta.id_venta)
                    self.ventas.eliminar(venta.id_venta)
                except mysql.connector.Error:
                    pass
            self.mostrar_error(e)
            return
        messagebox.showinfo("Listo", f"Se agregó la venta con el ID {venta.id_venta}")
        self.limpiar()
        self.refrescar()
        self.mostrar_en_panel(texto)
        self.abrir_ticket(texto)

    def _texto_de_venta(self, id_venta):
        venta = self.ventas.leer_por_id(id_venta)
        if venta is None:
            return None
        detalle = self.detalles.leer_por_venta(id_venta)
        lineas = []
        for d in detalle:
            producto = self.catalogo.get(d.id_producto)
            nombre = producto.nombre if producto else str(d.id_producto)
            lineas.append((d.cantidad, nombre, d.precio, d.descuento))
        return ticket.armar_ticket(
            venta.id_venta, venta.fecha,
            self.nombres_clientes.get(venta.id_cliente, venta.id_cliente),
            self.nombres_vendedores.get(venta.id_vendedor, venta.id_vendedor),
            lineas, venta.total,
        )

    def seleccionar_venta(self, evento):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        id_venta = int(self.tabla.item(seleccion[0])["values"][0])
        try:
            texto = self._texto_de_venta(id_venta)
        except mysql.connector.Error as e:
            self.mostrar_error(e)
            return
        if texto:
            self.mostrar_en_panel(texto)

    def ver_ticket(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Falta elegir", "Selecciona una venta de la tabla")
            return
        id_venta = int(self.tabla.item(seleccion[0])["values"][0])
        try:
            texto = self._texto_de_venta(id_venta)
        except mysql.connector.Error as e:
            self.mostrar_error(e)
            return
        if texto:
            self.mostrar_en_panel(texto)
            self.abrir_ticket(texto)

    def abrir_ticket(self, texto):
        ventana = tk.Toplevel(self)
        ventana.title("Ticket de venta")
        ventana.configure(bg="white")
        caja = tk.Text(
            ventana, width=ticket.ANCHO, height=texto.count("\n") + 3,
            font=("Courier", 15), bg="white", fg="black", relief="flat", padx=14, pady=12,
        )
        caja.insert("1.0", texto)
        caja.tag_configure("total", font=("Courier", 20, "bold"))
        for i, linea in enumerate(texto.split("\n"), start=1):
            if linea.strip().startswith("TOTAL $"):
                caja.tag_add("total", f"{i}.0", f"{i}.end")
        caja.config(state="disabled")
        caja.pack(padx=10, pady=10)
        ttk.Button(ventana, text="Cerrar", command=ventana.destroy).pack(pady=(0, 10))

    def eliminar(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Falta elegir", "Selecciona una venta de la tabla")
            return
        id_venta = int(self.tabla.item(seleccion[0])["values"][0])
        if not messagebox.askyesno("Confirmar", f"¿Eliminar la venta con el ID {id_venta}?"):
            return
        try:
            self.detalles.eliminar_por_venta(id_venta)
            self.ventas.eliminar(id_venta)
            messagebox.showinfo("Listo", f"Se eliminó la venta con el ID {id_venta}")
            self.limpiar()
            self.refrescar()
        except mysql.connector.Error as e:
            self.mostrar_error(e)

    def mostrar_error(self, e):
        if e.errno == 1054:
            mensaje = (
                "Falta la columna Descuento en Detalle_Ventas, "
                "corre el ALTER TABLE que viene en el Readme"
            )
        elif e.errno == 1451:
            mensaje = "No se puede eliminar porque tiene registros relacionados"
        elif e.errno == 1452:
            mensaje = "Alguno de los datos elegidos ya no existe"
        elif e.errno == 1062:
            mensaje = "Ese dato ya existe y no se puede repetir"
        elif e.errno in (1142, 1044, 1045):
            mensaje = "Tu usuario no tiene permiso para esta operación"
        else:
            mensaje = f"Error de base de datos: {e}"
        messagebox.showerror("Error", mensaje)
