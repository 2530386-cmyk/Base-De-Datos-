# Tienda - Equipo 3

Aplicación de escritorio en Python para manejar la base de datos Tienda con formularios. Trabaja con seis tablas en la base de datos (`categoria_productos`, `Productos`, `Cliente`, `Vendedor`, `Ventas` y `Detalle_Ventas`) y cinco apartados en la ventana: Categorías, Productos, Clientes, Vendedores y Ventas.

En el apartado Ventas se captura la venta y su detalle en una sola pantalla con ticket grande (cantidad, descripción, precio unitario, descuento y total), pero por detrás se guarda por separado en `Ventas` y en `Detalle_Ventas`.

Materia: Base de Datos, Universidad Politécnica de Victoria. Profesor: Hugo Germán Reyes Anastacio.

## Integrantes

- Daniel Alejandro Moreno Heredia, 2530386
- Mario Alberto Guardiola Sánchez, 2530016
- Fernando Gael Vázquez Cortez, 2530095
- Christopher Zaid Valdez Aguirre, 2330385
- Ángel Emiliano García Terán, 2530565

## Carpetas y archivos

```
Con/        conexión a la base de datos y configuración
DAO/        clases que hacen el CRUD en la base de datos
DTO/        clases que guardan los datos de cada tabla
FE/         ventana de la aplicación, ticket y validaciones
maven.txt   aviso de que no se usa Maven
pip.txt     librerías de Python
Readme.md   este archivo
.env        datos de conexión
dump.sql    base de datos y usuarios
```

## Windows con XAMPP

1. Prender MySQL en el panel de XAMPP.
2. En phpMyAdmin, pestaña Importar, cargar `dump.sql`.
3. En una terminal dentro de la carpeta del proyecto:

```
pip install -r pip.txt
python FE/app.py
```

## Linux (Ubuntu o Lubuntu)

1. Instalar lo necesario:

```
sudo apt update
sudo apt install python3 python3-venv python3-tk
```

2. Prender XAMPP y cargar `dump.sql` en phpMyAdmin (o desde MySQL/MariaDB):

```
sudo /opt/lampp/lampp start
```

3. Crear el entorno de Python e instalar las librerías:

```
python3 -m venv venv
source venv/bin/activate
pip install -r pip.txt
```

4. Abrir la aplicación:

```
python FE/app.py
```

## Usuarios de la base de datos

- `equipo3_admin`: maneja la estructura, puede crear, cambiar y borrar tablas.
- `equipo3_lectura`: solo consulta.
- `equipo3_rw`: consulta, agrega, cambia y borra registros.

La aplicación entra con el de lectura para mostrar los datos y con el de escritura para agregar, cambiar y borrar.

## Columna Descuento (si la base ya estaba creada)

Si ya habías importado un `dump.sql` anterior sin esta columna, agrégala una sola vez en la pestaña SQL de phpMyAdmin:

```
alter table Detalle_Ventas add column Descuento decimal(5,2) not null default 0;
```
