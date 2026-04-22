create table pacientes (
    id serial primary key,
    cedula varchar(10) unique not null,
    nombre varchar(100) not null,
    apellido varchar(100) not null,
    edad int not null check (edad between 0 and 120),
    telefono varchar(15) not null,
    email varchar(100) not null,
    fecha_registro timestamp not null default current_timestamp
);
