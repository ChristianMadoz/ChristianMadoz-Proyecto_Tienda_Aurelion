# Estructura de la base de datos

La BD puede organizarse en un esquema relacional con las siguientes tablas principales:

1. Clientes

Campos: cliente_id, nombre, email, teléfono, fecha_registro, segmento, ubicación

Tipo: tabla de entidades

Relación: uno a muchos con ventas

2. Productos

Campos: producto_id, nombre, categoría, precio, stock, marca, fecha_alta

Tipo: tabla de catálogo

Relación: uno a muchos con detalle_ventas

3. Ventas

Campos: venta_id, cliente_id, fecha_venta, total, medio_pago, descuento_aplicado

Tipo: tabla de transacciones

Relación: uno a muchos con detalle_ventas

4. Detalle_ventas

Campos: detalle_id, venta_id, producto_id, cantidad, precio_unitario, subtotal

Tipo: tabla de detalle

Relación: muchos a uno con ventas y productos

## Tipos de datos utilizados

| Campo | Tipo de dato sugerido |
|-------|-----------------------|
| ID (cliente, producto, venta) | INT o UUID (según escala) |
| Nombres, marcas | VARCHAR o TEXT |
| Fechas | DATE o TIMESTAMP |
| Precios, totales | DECIMAL(10,2) |
| Cantidades | INT |
| Segmentos, categorías | VARCHAR |

## Escalabilidad del sistema

**Escala actual (pequeña a mediana empresa)**

Volumen: decenas de miles de registros por tabla

Tecnología: SQLite, PostgreSQL o MySQL

Procesamiento: análisis batch con Python (pandas, SQLAlchemy)

**Escala futura (empresa en crecimiento)**

Volumen: millones de registros

Tecnología: PostgreSQL con particiones, o bases NoSQL como MongoDB para consultas rápidas

Procesamiento: pipelines con Apache Airflow, Spark o BigQuery

Almacenamiento: backups en la nube (AWS S3, Azure Blob)
