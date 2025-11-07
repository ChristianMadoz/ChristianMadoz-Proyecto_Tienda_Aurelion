# "Documentación Tienda Aurelion" #

## 1°- Tema: Optimización de Inventario y Análisis de Venta ##

La optimización del inventario se centra en tener la cantidad adecuada de productos para satisfacer la demanda, minimizando costos y maximizando la rentabilidad, mientras que análisis de ventas se enfoca en mejorar el proceso de ventas para maximisar los ingresos. Ambos se combinan para lograr un equilibrio entre tener suficiente stock para vender y evitar costos innecesarios, lo que resulta en mayor eficiencia y satisfacción del cliente.

Objetivo: Calcular métricas clave: productos más vendidos, ticket promedio, frecuencia de compra.
Agrupar clientes por comportamiento usando clustering (por ejemplo, K-Means).

## 2°- Problema: la tienda Aurelion registra sus transacciones en diferentes archivos de Excel, lo que permite conservar el historial comercial, pero no facilita la toma de decisiones estratégicas ##

La información se encuentra fragmentada y es utilizada únicamente con fines administrativos, sin extraer conocimiento útil acerca del comportamiento de los clientes, los productos más rentables o la estacionalidad de las ventas. Esta situación genera dificultades para responder a preguntas clave de gestión, tales como:

**¿Cuáles son los productos con mayor rotación** y cuáles representan pérdidas por baja demanda?
**¿Qué clientes realizan compras recurrentes** y cuáles presentan riesgo de abandono?
**¿Cuáles serán los niveles de ventas** en los próximos meses y cómo afectará esto al stock?

## 3°- Solución: Integración de bases de datos ##

Conectar las bases de datos de ventas, detalle de ventas, productos y clientes usando pandas y SQLAlchemy.

Beneficios esperados:
Aumento en la conversión de ventas.
Mejora en la fidelización de clientes.
Reducción de productos con baja rotación.
Toma de decisiones basada en datos.
