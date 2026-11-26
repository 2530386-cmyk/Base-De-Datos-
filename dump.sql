create database if not exists Tienda
  character set utf8mb4 collate utf8mb4_general_ci;
use Tienda;

create table if not exists categoria_productos (
  id_categoria int(11) not null auto_increment,
  nombre varchar(50) not null,
  descripcion varchar(100) default null,
  primary key (id_categoria),
  unique key uq_categoria_nombre (nombre)
);

create table if not exists Productos (
  ID_Producto int(11) not null auto_increment,
  Nombre_Producto varchar(100) not null,
  Precio_Producto decimal(10,2) not null,
  ID_Categoria int(11) not null,
  primary key (ID_Producto),
  unique key uq_producto_nombre (Nombre_Producto),
  constraint Productos_fk_categoria_productos
    foreign key (ID_Categoria)
    references categoria_productos (id_categoria)
);

create table if not exists Cliente (
  ID_Cliente int(11) not null auto_increment,
  Nombre_Cliente varchar(100) not null,
  Email varchar(100) not null,
  Ciudad varchar(100) not null,
  primary key (ID_Cliente),
  unique key uq_cliente_email (Email)
);

create table if not exists Vendedor (
  ID_Vendedor int(11) not null auto_increment,
  Nombre_Vendedor varchar(100) not null,
  primary key (ID_Vendedor),
  unique key uq_vendedor_nombre (Nombre_Vendedor)
);

create table if not exists Ventas (
  ID_Venta int(11) not null auto_increment,
  ID_Cliente int(11) not null,
  ID_Vendedor int(11) not null,
  Fecha_Venta date not null,
  Total_Venta decimal(10,2) not null,
  primary key (ID_Venta),
  constraint Ventas_fk_cliente
    foreign key (ID_Cliente) references Cliente (ID_Cliente),
  constraint Ventas_fk_vendedor
    foreign key (ID_Vendedor) references Vendedor (ID_Vendedor)
);

create table if not exists Detalle_Ventas (
  ID_Detalle int(11) not null auto_increment,
  ID_Venta int(11) not null,
  ID_Producto int(11) not null,
  Cantidad int(11) not null,
  Precio_Venta decimal(10,2) not null,
  Descuento decimal(5,2) not null default 0,
  primary key (ID_Detalle),
  unique key uq_detalle_venta_producto (ID_Venta, ID_Producto),
  constraint Detalle_Ventas_fk_venta
    foreign key (ID_Venta) references Ventas (ID_Venta),
  constraint Detalle_Ventas_fk_producto
    foreign key (ID_Producto) references Productos (ID_Producto)
);

drop user if exists 'equipo3_admin'@'%';
drop user if exists 'equipo3_lectura'@'%';
drop user if exists 'equipo3_rw'@'%';

create user 'equipo3_admin'@'%'
  identified by 'Equipo3_Admin_2026!';
grant create, alter, drop, index, references,
      create view, show view, create routine,
      alter routine
  on Tienda.* to 'equipo3_admin'@'%';

create user 'equipo3_lectura'@'%'
  identified by 'Equipo3_Lectura_2026!';
grant select on Tienda.* to 'equipo3_lectura'@'%';

create user 'equipo3_rw'@'%'
  identified by 'Equipo3_RW_2026!';
grant select, insert, update, delete
  on Tienda.* to 'equipo3_rw'@'%';

flush privileges;
