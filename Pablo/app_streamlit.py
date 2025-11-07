import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import calendar
import warnings

warnings.filterwarnings('ignore')

st.set_page_config(
    page_title="Análisis de Ventas Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


@st.cache_data
def cargar_datos():
    try:
        df = pd.read_csv('dataset_ventas_unificado.csv')
        df['fecha'] = pd.to_datetime(df['fecha'])
        df['fecha_alta'] = pd.to_datetime(df['fecha_alta'])
        return df
    except FileNotFoundError:
        st.error("❌ No se encontró dataset_ventas_unificado.csv")
        return None
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        return None


def crear_filtros_interactivos(df):
    """Crear filtros interactivos globales"""
    st.sidebar.markdown("## 🎛️ **Filtros Interactivos**")
    st.sidebar.markdown("---")

    # Filtro de fechas
    fecha_min = df['fecha'].min().date()
    fecha_max = df['fecha'].max().date()

    fechas_seleccionadas = st.sidebar.date_input(
        "📅 **Rango de fechas:**",
        value=(fecha_min, fecha_max),
        min_value=fecha_min,
        max_value=fecha_max
    )

    # Filtro de categorías
    categorias_disponibles = ['Todas'] + list(df['categoria'].unique())
    categoria_seleccionada = st.sidebar.selectbox(
        "🏷️ **Categoría:**",
        categorias_disponibles
    )

    # Filtro de ciudades
    ciudades_disponibles = ['Todas'] + sorted(list(df['ciudad'].unique()))
    ciudades_seleccionadas = st.sidebar.multiselect(
        "🏙️ **Ciudades:**",
        ciudades_disponibles[1:],  # Excluir 'Todas'
        default=ciudades_disponibles[1:]  # Seleccionar todas por defecto
    )

    # Filtro de rango de importes
    importe_min = float(df['importe'].min())
    importe_max = float(df['importe'].max())

    rango_importes = st.sidebar.slider(
        "💰 **Rango de importes ($):**",
        min_value=importe_min,
        max_value=importe_max,
        value=(importe_min, importe_max),
        step=100.0
    )

    # Aplicar filtros
    df_filtrado = df.copy()

    # Filtro de fechas
    if len(fechas_seleccionadas) == 2:
        fecha_inicio, fecha_fin = fechas_seleccionadas
        df_filtrado = df_filtrado[
            (df_filtrado['fecha'].dt.date >= fecha_inicio) &
            (df_filtrado['fecha'].dt.date <= fecha_fin)
        ]

    # Filtro de categoría
    if categoria_seleccionada != 'Todas':
        df_filtrado = df_filtrado[df_filtrado['categoria']
                                  == categoria_seleccionada]

    # Filtro de ciudades
    if ciudades_seleccionadas:
        df_filtrado = df_filtrado[df_filtrado['ciudad'].isin(
            ciudades_seleccionadas)]

    # Filtro de importes
    df_filtrado = df_filtrado[
        (df_filtrado['importe'] >= rango_importes[0]) &
        (df_filtrado['importe'] <= rango_importes[1])
    ]

    # Mostrar información de filtros aplicados
    if len(df_filtrado) != len(df):
        st.sidebar.markdown(f"""
        ### 📊 **Datos Filtrados:**
        - **Registros mostrados:** {len(df_filtrado):,} de {len(df):,}
        - **Porcentaje:** {len(df_filtrado)/len(df)*100:.1f}%
        - **Ventas filtradas:** ${df_filtrado['importe'].sum():,.0f}
        """)

        if len(df_filtrado) == 0:
            st.sidebar.warning("⚠️ Los filtros no devuelven resultados")

    # Botón de descarga del dataset
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📥 **Descarga de Datos**")

    # Información sobre los datos disponibles
    st.sidebar.markdown(f"""
    **📊 Datos disponibles:**
    - **Filtrados:** {len(df_filtrado):,} registros
    - **Completos:** {len(df):,} registros
    - **Columnas:** {len(df.columns)} variables
    """)

    # Preparar CSV para descarga
    csv_data = df_filtrado.to_csv(index=False, encoding='utf-8')

    # Botón de descarga con datos filtrados
    st.sidebar.download_button(
        label="📊 Descargar datos filtrados (CSV)",
        data=csv_data,
        file_name=f"datos_ventas_filtrados_{len(df_filtrado)}_registros.csv",
        mime="text/csv",
        help="Descarga los datos actualmente visibles según los filtros aplicados",
        use_container_width=True
    )

    # Botón de descarga con dataset completo
    csv_completo = df.to_csv(index=False, encoding='utf-8')
    st.sidebar.download_button(
        label="💾 Descargar dataset completo (CSV)",
        data=csv_completo,
        file_name="dataset_ventas_completo.csv",
        mime="text/csv",
        help="Descarga el dataset completo sin filtros (343 registros)",
        use_container_width=True
    )

    return df_filtrado


def crear_metricas(df):
    st.markdown("### 💼 **Resumen Ejecutivo del Negocio**")
    st.markdown("---")

    # Calcular métricas principales
    total_ventas = df['importe'].sum()
    total_transacciones = df['id_venta'].nunique()
    ticket_promedio = total_ventas / total_transacciones
    clientes_unicos = df['id_cliente'].nunique()
    productos_unicos = df['id_producto'].nunique()
    periodo_inicio = df['fecha'].min().strftime('%d/%m/%Y')
    periodo_fin = df['fecha'].max().strftime('%d/%m/%Y')

    # Métricas principales en columnas
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("💰 Total Ventas", f"${total_ventas:,.0f}",
                  delta="Período completo analizado")
    with col2:
        st.metric("🛒 Transacciones", f"{total_transacciones:,}",
                  delta=f"{len(df)} items vendidos")
    with col3:
        st.metric("🎯 Ticket Promedio", f"${ticket_promedio:.0f}",
                  delta=f"Rango: ${df['importe'].min():.0f} - ${df['importe'].max():.0f}")
    with col4:
        st.metric("👥 Clientes Únicos", f"{clientes_unicos:,}",
                  delta=f"{productos_unicos} productos diferentes")

    # Insights del negocio
    st.markdown("### 🔍 **Insights Clave del Análisis**")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        **📈 Rendimiento Comercial:**
        - **Volumen de negocio:** $2.65 millones en 6 meses
        - **Frecuencia de compra:** 120 transacciones únicas
        - **Diversificación:** 95 productos activos en el catálogo
        - **Base de clientes:** 67 clientes activos registrados
        
        **🎯 Indicadores de Eficiencia:**
        - **Ticket promedio elevado:** $22,095 por transacción
        - **Penetración de productos:** 2.86 items promedio por venta
        - **Período de análisis:** {inicio} al {fin}
        """.format(inicio=periodo_inicio, fin=periodo_fin))

    with col2:
        # Top categorías
        ventas_categoria = df.groupby('categoria')['importe'].agg([
            'sum', 'count']).round(0)
        ventas_categoria.columns = ['Total ($)', 'Transacciones']
        ventas_categoria['Participación (%)'] = (
            ventas_categoria['Total ($)'] / total_ventas * 100).round(1)

        st.markdown("**🏷️ Rendimiento por Categoría:**")
        st.dataframe(ventas_categoria.sort_values('Total ($)', ascending=False),
                     use_container_width=True)

        # Top ciudades
        top_ciudades = df.groupby('ciudad')['importe'].sum(
        ).sort_values(ascending=False).head(3)

        if len(top_ciudades) > 0:
            st.markdown("**🏙️ Top Mercados Geográficos:**")
            ciudades_texto = []
            for i, (ciudad, ventas) in enumerate(top_ciudades.items()):
                porcentaje = ventas / total_ventas * 100
                ciudades_texto.append(
                    f"{i+1}. **{ciudad}:** ${ventas:,.0f} ({porcentaje:.1f}%)")

            st.markdown("\n".join(ciudades_texto))
        else:
            st.markdown("**🏙️ No hay datos de ciudades disponibles**")


def grafico_temporal(df):
    st.markdown("### 📈 **Análisis de Evolución Temporal Interactivo**")
    st.markdown("---")

    # Controles interactivos para análisis temporal
    col_control1, col_control2, col_control3 = st.columns(3)

    with col_control1:
        granularidad = st.selectbox(
            "📊 **Granularidad temporal:**",
            ["Mensual", "Trimestral", "Semanal"],
            index=0
        )

    with col_control2:
        metrica = st.selectbox(
            "📈 **Métrica a analizar:**",
            ["Ventas ($)", "Cantidad de transacciones", "Ticket promedio"],
            index=0
        )

    with col_control3:
        mostrar_tendencia = st.checkbox(
            "📊 Mostrar línea de tendencia", value=True)

    # Preparar datos según granularidad
    if granularidad == "Mensual":
        if metrica == "Ventas ($)":
            datos_agrupados = df.groupby(['año', 'mes'])[
                'importe'].sum().reset_index()
            datos_agrupados['fecha'] = datos_agrupados.apply(
                lambda x: pd.to_datetime(f"{int(x['año'])}-{int(x['mes'])}-01"), axis=1)
            datos_agrupados['valor'] = datos_agrupados['importe']
            ylabel = "Ventas ($)"
        elif metrica == "Cantidad de transacciones":
            datos_agrupados = df.groupby(['año', 'mes'])[
                'id_venta'].nunique().reset_index()
            datos_agrupados['fecha'] = datos_agrupados.apply(
                lambda x: pd.to_datetime(f"{int(x['año'])}-{int(x['mes'])}-01"), axis=1)
            datos_agrupados['valor'] = datos_agrupados['id_venta']
            ylabel = "Transacciones"
        else:  # Ticket promedio
            ventas_mes = df.groupby(['año', 'mes'])[
                'importe'].sum().reset_index()
            trans_mes = df.groupby(['año', 'mes'])[
                'id_venta'].nunique().reset_index()
            datos_agrupados = ventas_mes.merge(trans_mes, on=['año', 'mes'])
            datos_agrupados['fecha'] = datos_agrupados.apply(
                lambda x: pd.to_datetime(f"{int(x['año'])}-{int(x['mes'])}-01"), axis=1)
            datos_agrupados['valor'] = datos_agrupados['importe'] / \
                datos_agrupados['id_venta']
            ylabel = "Ticket Promedio ($)"

    elif granularidad == "Trimestral":
        df['trimestre'] = df['fecha'].dt.quarter
        if metrica == "Ventas ($)":
            datos_agrupados = df.groupby(['año', 'trimestre'])[
                'importe'].sum().reset_index()
            datos_agrupados['valor'] = datos_agrupados['importe']
            ylabel = "Ventas ($)"
        elif metrica == "Cantidad de transacciones":
            datos_agrupados = df.groupby(['año', 'trimestre'])[
                'id_venta'].nunique().reset_index()
            datos_agrupados['valor'] = datos_agrupados['id_venta']
            ylabel = "Transacciones"
        else:
            ventas_trim = df.groupby(['año', 'trimestre'])[
                'importe'].sum().reset_index()
            trans_trim = df.groupby(['año', 'trimestre'])[
                'id_venta'].nunique().reset_index()
            datos_agrupados = ventas_trim.merge(
                trans_trim, on=['año', 'trimestre'])
            datos_agrupados['valor'] = datos_agrupados['importe'] / \
                datos_agrupados['id_venta']
            ylabel = "Ticket Promedio ($)"

        datos_agrupados['fecha'] = pd.to_datetime(datos_agrupados['año'].astype(str) + '-' +
                                                  (datos_agrupados['trimestre'] * 3).astype(str).str.zfill(2) + '-01')

    else:  # Semanal
        df['semana'] = df['fecha'].dt.isocalendar().week
        if metrica == "Ventas ($)":
            datos_agrupados = df.groupby([df['fecha'].dt.to_period('W')])[
                'importe'].sum().reset_index()
            datos_agrupados['valor'] = datos_agrupados['importe']
            ylabel = "Ventas ($)"
        elif metrica == "Cantidad de transacciones":
            datos_agrupados = df.groupby([df['fecha'].dt.to_period('W')])[
                'id_venta'].nunique().reset_index()
            datos_agrupados['valor'] = datos_agrupados['id_venta']
            ylabel = "Transacciones"
        else:
            ventas_sem = df.groupby([df['fecha'].dt.to_period('W')])[
                'importe'].sum().reset_index()
            trans_sem = df.groupby([df['fecha'].dt.to_period('W')])[
                'id_venta'].nunique().reset_index()
            datos_agrupados = ventas_sem.merge(trans_sem, on='fecha')
            datos_agrupados['valor'] = datos_agrupados['importe'] / \
                datos_agrupados['id_venta']
            ylabel = "Ticket Promedio ($)"

        datos_agrupados['fecha'] = datos_agrupados['fecha'].dt.start_time

    # Crear gráfico interactivo
    fig = px.line(datos_agrupados, x='fecha', y='valor',
                  title=f"Evolución {granularidad} - {metrica}",
                  labels={'valor': ylabel, 'fecha': 'Período'})

    fig.update_traces(line_color='#1f77b4', line_width=4, marker_size=8)

    # Agregar línea de tendencia si se solicita
    if mostrar_tendencia and len(datos_agrupados) > 2:
        import numpy as np  # Importar numpy siempre

        try:
            from sklearn.linear_model import LinearRegression

            # Preparar datos para regresión
            x_numeric = np.arange(len(datos_agrupados)).reshape(-1, 1)
            y_numeric = datos_agrupados['valor'].values

            reg = LinearRegression().fit(x_numeric, y_numeric)
            tendencia = reg.predict(x_numeric)

            fig.add_scatter(x=datos_agrupados['fecha'], y=tendencia,
                            mode='lines', name='Tendencia',
                            line=dict(color='red', width=2, dash='dash'))
        except ImportError:
            # Tendencia simple sin sklearn usando numpy
            x_numeric = np.arange(len(datos_agrupados))
            y_numeric = datos_agrupados['valor'].values

            # Calcular tendencia lineal manualmente
            x_mean = np.mean(x_numeric)
            y_mean = np.mean(y_numeric)

            numerator = np.sum((x_numeric - x_mean) * (y_numeric - y_mean))
            denominator = np.sum((x_numeric - x_mean) ** 2)

            if denominator != 0:
                slope = numerator / denominator
                intercept = y_mean - slope * x_mean
                tendencia = slope * x_numeric + intercept

                fig.add_scatter(x=datos_agrupados['fecha'], y=tendencia,
                                mode='lines', name='Tendencia',
                                line=dict(color='red', width=2, dash='dash'))

    fig.update_layout(height=450, hovermode='x unified')
    st.plotly_chart(fig, use_container_width=True)

    # Análisis interactivo detallado
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 📊 **Estadísticas del Período**")

        valor_max = datos_agrupados['valor'].max()
        valor_min = datos_agrupados['valor'].min()
        valor_promedio = datos_agrupados['valor'].mean()
        crecimiento = ((datos_agrupados['valor'].iloc[-1] - datos_agrupados['valor'].iloc[0]) /
                       datos_agrupados['valor'].iloc[0] * 100) if len(datos_agrupados) > 1 else 0

        st.metric("📈 Valor Máximo",
                  f"${valor_max:,.0f}" if '$' in ylabel else f"{valor_max:,.0f}")
        st.metric("📉 Valor Mínimo",
                  f"${valor_min:,.0f}" if '$' in ylabel else f"{valor_min:,.0f}")
        st.metric(
            "📊 Promedio", f"${valor_promedio:,.0f}" if '$' in ylabel else f"{valor_promedio:,.0f}")
        st.metric("🎯 Crecimiento Total", f"{crecimiento:+.1f}%")

    with col2:
        st.markdown("#### 🎯 **Análisis Interactivo de Datos**")

        # Permitir seleccionar un punto específico
        periodo_seleccionado = st.selectbox(
            "🔍 **Analizar período específico:**",
            range(len(datos_agrupados)),
            format_func=lambda x: datos_agrupados.iloc[x]['fecha'].strftime(
                '%Y-%m-%d')
        )

        if periodo_seleccionado is not None:
            periodo_data = datos_agrupados.iloc[periodo_seleccionado]
            valor_periodo = periodo_data['valor']
            fecha_periodo = periodo_data['fecha']

            # Comparar con promedio
            diferencia_promedio = (
                (valor_periodo - valor_promedio) / valor_promedio * 100)

            st.markdown(f"""
            **📅 Período:** {fecha_periodo.strftime('%Y-%m-%d')}
            **💰 Valor:** {valor_periodo:,.0f}
            **📊 vs Promedio:** {diferencia_promedio:+.1f}%
            **🏆 Ranking:** {sorted(datos_agrupados['valor'], reverse=True).index(valor_periodo) + 1} de {len(datos_agrupados)}
            """)

            # Mostrar datos del período filtrado
            if granularidad == "Mensual":
                datos_periodo = df[(df['fecha'].dt.year == periodo_data.get('año', fecha_periodo.year)) &
                                   (df['fecha'].dt.month == periodo_data.get('mes', fecha_periodo.month))]
            else:
                datos_periodo = df[df['fecha'].dt.to_period(
                    granularidad[0]).dt.start_time == fecha_periodo]

            if len(datos_periodo) > 0:
                st.markdown(f"""
                **🔍 Detalle del período:**
                - Transacciones: {datos_periodo['id_venta'].nunique()}
                - Clientes únicos: {datos_periodo['id_cliente'].nunique()}
                - Productos vendidos: {datos_periodo['id_producto'].nunique()}
                """)

    # Gráfico de comparación interactivo
    if st.checkbox("📊 Mostrar comparación por categorías", value=False):
        st.markdown("#### 🏷️ **Evolución por Categoría**")

        # Datos por categoría y período
        if granularidad == "Mensual":
            datos_categoria = df.groupby(['año', 'mes', 'categoria'])[
                'importe'].sum().reset_index()
            datos_categoria['fecha'] = datos_categoria.apply(
                lambda x: pd.to_datetime(f"{int(x['año'])}-{int(x['mes'])}-01"), axis=1)
        elif granularidad == "Trimestral":
            datos_categoria = df.groupby([df['fecha'].dt.quarter, 'categoria'])[
                'importe'].sum().reset_index()
            datos_categoria['fecha'] = pd.to_datetime(
                '2024-' + (datos_categoria['fecha'] * 3).astype(str).str.zfill(2) + '-01')
        else:
            datos_categoria = df.groupby([df['fecha'].dt.to_period('W'), 'categoria'])[
                'importe'].sum().reset_index()
            datos_categoria['fecha'] = datos_categoria['fecha'].dt.start_time

        fig_cat = px.line(datos_categoria, x='fecha', y='importe', color='categoria',
                          title=f"Evolución {granularidad} por Categoría")
        fig_cat.update_layout(height=400)
        st.plotly_chart(fig_cat, use_container_width=True)

    with col1:
        st.markdown("#### 📊 **Análisis de Tendencias**")

        # Crear datos específicos para análisis de tendencias mensuales
        if granularidad == "Mensual":
            ventas_mes = df.groupby(['año', 'mes'])[
                'importe'].sum().reset_index()
            ventas_mes['mes_nombre'] = ventas_mes.apply(
                lambda x: f"{calendar.month_name[int(x['mes'])]} {int(x['año'])}", axis=1)
        else:
            # Para otras granularidades, usar datos_agrupados
            ventas_mes = datos_agrupados.copy()
            ventas_mes['mes_nombre'] = ventas_mes['fecha'].dt.strftime('%B %Y')
            ventas_mes = ventas_mes.rename(columns={'valor': 'importe'})

        # Calcular métricas temporales
        if len(ventas_mes) > 0:
            mejor_mes = ventas_mes.loc[ventas_mes['importe'].idxmax()]
            peor_mes = ventas_mes.loc[ventas_mes['importe'].idxmin()]
            crecimiento = ((ventas_mes['importe'].iloc[-1] -
                           ventas_mes['importe'].iloc[0]) / ventas_mes['importe'].iloc[0] * 100)

            # Convertir a float para asegurar formateo correcto
            mejor_valor = float(mejor_mes['importe']) if not pd.isna(
                mejor_mes['importe']) else 0
            peor_valor = float(peor_mes['importe']) if not pd.isna(
                peor_mes['importe']) else 0
            total_ventas = float(ventas_mes['importe'].sum()) if not pd.isna(
                ventas_mes['importe'].sum()) else 1

            st.markdown(f"""
            **🏆 Mejor mes:** {mejor_mes['mes_nombre']}
            - Ventas: ${mejor_valor:,.0f}
            - Representa el {mejor_valor/total_ventas*100:.1f}% del total
            
            **📉 Mes más bajo:** {peor_mes['mes_nombre']}
            - Ventas: ${peor_valor:,.0f}
            - Diferencia vs mejor mes: ${mejor_valor - peor_valor:,.0f}
            
            **📈 Crecimiento período:** {crecimiento:+.1f}%
            """)
        else:
            st.markdown(
                "**📊 No hay datos suficientes para análisis temporal**")

    with col2:
        st.markdown("#### 🎯 **Insights Estacionales**")

        # Análisis por trimestre
        df['trimestre'] = df['fecha'].dt.quarter
        ventas_trimestre = df.groupby(
            'trimestre')['importe'].sum().reset_index()

        st.markdown("**Rendimiento por Trimestre:**")
        for _, row in ventas_trimestre.iterrows():
            trimestre_nombre = f"Q{int(row['trimestre'])} 2024"
            porcentaje = row['importe'] / \
                ventas_trimestre['importe'].sum() * 100
            st.markdown(
                f"- **{trimestre_nombre}:** ${row['importe']:,.0f} ({porcentaje:.1f}%)")

        # Análisis de volatilidad
        volatilidad = ventas_mes['importe'].std(
        ) / ventas_mes['importe'].mean() * 100
        st.markdown(f"""
        
        **📊 Análisis de Estabilidad:**
        - **Volatilidad:** {volatilidad:.1f}%
        - **Promedio mensual:** ${ventas_mes['importe'].mean():,.0f}
        - **Rango de variación:** ${ventas_mes['importe'].max() - ventas_mes['importe'].min():,.0f}
        """)


def grafico_categorias(df):
    st.markdown("### 🏷️ **Análisis Interactivo de Categorías y Geografía**")
    st.markdown("---")

    # Controles interactivos
    col_control1, col_control2, col_control3 = st.columns(3)

    with col_control1:
        tipo_analisis = st.selectbox(
            "📊 **Tipo de análisis:**",
            ["Ventas ($)", "Cantidad de transacciones",
             "Clientes únicos", "Productos únicos"]
        )

    with col_control2:
        tipo_grafico = st.selectbox(
            "📈 **Tipo de visualización:**",
            ["Gráfico de torta", "Gráfico de barras", "Treemap"]
        )

    with col_control3:
        mostrar_detalle = st.checkbox(
            "🔍 Mostrar análisis detallado", value=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 📦 **Análisis por Categoría**")

        # Preparar datos según el tipo de análisis
        if tipo_analisis == "Ventas ($)":
            datos_cat = df.groupby('categoria')['importe'].sum().reset_index()
            datos_cat.columns = ['categoria', 'valor']
            label_valor = "Ventas ($)"
        elif tipo_analisis == "Cantidad de transacciones":
            datos_cat = df.groupby('categoria')[
                'id_venta'].nunique().reset_index()
            datos_cat.columns = ['categoria', 'valor']
            label_valor = "Transacciones"
        elif tipo_analisis == "Clientes únicos":
            datos_cat = df.groupby('categoria')[
                'id_cliente'].nunique().reset_index()
            datos_cat.columns = ['categoria', 'valor']
            label_valor = "Clientes"
        else:  # Productos únicos
            datos_cat = df.groupby('categoria')[
                'id_producto'].nunique().reset_index()
            datos_cat.columns = ['categoria', 'valor']
            label_valor = "Productos"

        datos_cat['porcentaje'] = (
            datos_cat['valor'] / datos_cat['valor'].sum() * 100).round(1)
        datos_cat = datos_cat.sort_values('valor', ascending=False)

        # Crear visualización según tipo seleccionado
        if tipo_grafico == "Gráfico de torta":
            fig_cat = px.pie(datos_cat, values='valor', names='categoria',
                             title=f"Distribución de {tipo_analisis}",
                             color_discrete_sequence=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4'])
            fig_cat.update_traces(textposition='inside',
                                  textinfo='percent+label+value')

        elif tipo_grafico == "Gráfico de barras":
            fig_cat = px.bar(datos_cat, x='categoria', y='valor',
                             title=f"Distribución de {tipo_analisis}",
                             color='valor',
                             color_continuous_scale='Blues')
            fig_cat.update_layout(xaxis_title="Categoría",
                                  yaxis_title=label_valor)

        else:  # Treemap
            fig_cat = px.treemap(datos_cat, path=['categoria'], values='valor',
                                 title=f"Distribución de {tipo_analisis}",
                                 color='valor',
                                 color_continuous_scale='Blues')

        st.plotly_chart(fig_cat, use_container_width=True)

        # Tabla interactiva de categorías
        if mostrar_detalle:
            st.markdown("**📊 Tabla de Análisis Detallado:**")

            # Crear tabla completa con múltiples métricas
            tabla_completa = df.groupby('categoria').agg({
                'importe': ['sum', 'mean', 'count'],
                'id_venta': 'nunique',
                'id_cliente': 'nunique',
                'id_producto': 'nunique'
            }).round(0)

            tabla_completa.columns = ['Total_Ventas', 'Ticket_Promedio', 'Items_Vendidos',
                                      'Transacciones', 'Clientes', 'Productos']
            tabla_completa = tabla_completa.sort_values(
                'Total_Ventas', ascending=False)

            # Agregar porcentajes
            tabla_completa['Participacion_%'] = (tabla_completa['Total_Ventas'] /
                                                 tabla_completa['Total_Ventas'].sum() * 100).round(1)

            st.dataframe(tabla_completa, use_container_width=True)

    with col2:
        st.markdown("#### 🗺️ **Análisis Geográfico Interactivo**")

        # Control para número de ciudades a mostrar
        num_ciudades = st.slider(
            "🏙️ **Número de ciudades a mostrar:**", 5, 15, 8)

        # Selector de métrica geográfica
        metrica_geo = st.selectbox(
            "📊 **Métrica geográfica:**",
            ["Ventas totales", "Ticket promedio",
                "Transacciones", "Clientes únicos"],
            key="metrica_geo"
        )

        # Preparar datos geográficos
        if metrica_geo == "Ventas totales":
            datos_geo = df.groupby('ciudad')['importe'].sum().reset_index()
            datos_geo.columns = ['ciudad', 'valor']
            label_geo = "Ventas ($)"
        elif metrica_geo == "Ticket promedio":
            ventas_ciudad = df.groupby('ciudad')['importe'].sum()
            trans_ciudad = df.groupby('ciudad')['id_venta'].nunique()
            datos_geo = pd.DataFrame({
                'ciudad': ventas_ciudad.index,
                'valor': (ventas_ciudad / trans_ciudad).fillna(0)
            })
            label_geo = "Ticket Promedio ($)"
        elif metrica_geo == "Transacciones":
            datos_geo = df.groupby('ciudad')[
                'id_venta'].nunique().reset_index()
            datos_geo.columns = ['ciudad', 'valor']
            label_geo = "Transacciones"
        else:  # Clientes únicos
            datos_geo = df.groupby('ciudad')[
                'id_cliente'].nunique().reset_index()
            datos_geo.columns = ['ciudad', 'valor']
            label_geo = "Clientes"

        datos_geo = datos_geo.sort_values(
            'valor', ascending=False).head(num_ciudades)

        # Gráfico geográfico
        fig_geo = px.bar(datos_geo, x='valor', y='ciudad',
                         orientation='h',
                         title=f"Top {num_ciudades} Ciudades - {metrica_geo}",
                         labels={'valor': label_geo, 'ciudad': 'Ciudad'},
                         color='valor',
                         color_continuous_scale='Greens')
        fig_geo.update_layout(height=400)
        st.plotly_chart(fig_geo, use_container_width=True)

        # Análisis de concentración geográfica
        if mostrar_detalle:
            st.markdown("**🎯 Análisis de Concentración:**")

            total_valor = datos_geo['valor'].sum()
            top3_valor = datos_geo.head(3)['valor'].sum()
            concentracion = (top3_valor / total_valor *
                             100) if total_valor > 0 else 0

            st.markdown(f"""
            **📊 Métricas de Concentración:**
            - **Top 3 ciudades:** {concentracion:.1f}% del total
            - **Ciudad líder:** {datos_geo.iloc[0]['ciudad']} ({datos_geo.iloc[0]['valor']:,.0f})
            - **Cobertura total:** {len(df['ciudad'].unique())} ciudades
            - **Ciudades top 50%:** {len(datos_geo[datos_geo['valor'].cumsum() <= total_valor * 0.5]) + 1}
            """)

    # Análisis cruzado interactivo
    if st.checkbox("🔍 Análisis cruzado Categoría x Ciudad", value=False):
        st.markdown("#### 🎯 **Análisis Cruzado Interactivo**")

        # Crear tabla cruzada
        tabla_cruzada = df.pivot_table(
            values='importe',
            index='categoria',
            columns='ciudad',
            aggfunc='sum',
            fill_value=0
        )

        # Mostrar solo las ciudades más importantes
        ciudades_importantes = datos_geo.head(6)['ciudad'].tolist()
        tabla_cruzada_filtrada = tabla_cruzada[ciudades_importantes]

        # Heatmap interactivo
        fig_heatmap = px.imshow(tabla_cruzada_filtrada,
                                title="Ventas por Categoría y Ciudad",
                                color_continuous_scale='Blues',
                                aspect='auto')
        fig_heatmap.update_layout(height=300)
        st.plotly_chart(fig_heatmap, use_container_width=True)

        # Selector interactivo para análisis específico
        col_analisis1, col_analisis2 = st.columns(2)

        with col_analisis1:
            categoria_seleccionada = st.selectbox(
                "🏷️ **Seleccionar categoría:**",
                df['categoria'].unique()
            )

            # Datos de la categoría seleccionada
            datos_categoria = df[df['categoria'] == categoria_seleccionada]
            ciudades_categoria = datos_categoria.groupby(
                'ciudad')['importe'].sum().sort_values(ascending=False).head(5)

            st.markdown(f"**Top ciudades en {categoria_seleccionada}:**")
            for i, (ciudad, ventas) in enumerate(ciudades_categoria.items(), 1):
                st.markdown(f"{i}. **{ciudad}:** ${ventas:,.0f}")

        with col_analisis2:
            ciudad_seleccionada = st.selectbox(
                "🏙️ **Seleccionar ciudad:**",
                sorted(df['ciudad'].unique())
            )

            # Datos de la ciudad seleccionada
            datos_ciudad = df[df['ciudad'] == ciudad_seleccionada]
            categorias_ciudad = datos_ciudad.groupby(
                'categoria')['importe'].sum().sort_values(ascending=False)

            st.markdown(f"**Categorías en {ciudad_seleccionada}:**")
            for categoria, ventas in categorias_ciudad.items():
                porcentaje = ventas / categorias_ciudad.sum() * 100
                st.markdown(
                    f"• **{categoria}:** ${ventas:,.0f} ({porcentaje:.1f}%)")

        # Análisis detallado por categoría
        ventas_cat = df.groupby('categoria')['importe'].sum().reset_index()
        ventas_cat['porcentaje'] = (
            ventas_cat['importe'] / ventas_cat['importe'].sum() * 100).round(1)
        ventas_cat = ventas_cat.sort_values('importe', ascending=False)

        st.markdown("**🔍 Análisis Detallado:**")
        for _, row in ventas_cat.iterrows():
            cat_data = df[df['categoria'] == row['categoria']]
            promedio_ticket = cat_data['importe'].mean()
            transacciones = len(cat_data)
            st.markdown(f"""
            **{row['categoria']}:**
            - Ventas: ${row['importe']:,.0f} ({row['porcentaje']}%)
            - Transacciones: {transacciones}
            - Ticket promedio: ${promedio_ticket:.0f}
            """)

    with col2:
        st.markdown("#### 🗺️ **Distribución Geográfica**")

        # Análisis completo de ciudades
        ciudades_analisis = df.groupby('ciudad').agg({
            'importe': ['sum', 'mean', 'count'],
            'id_cliente': 'nunique'
        }).round(0)
        ciudades_analisis.columns = [
            'Total_Ventas', 'Ticket_Promedio', 'Transacciones', 'Clientes']
        ciudades_analisis = ciudades_analisis.sort_values(
            'Total_Ventas', ascending=False)

        # Top ciudades gráfico
        top_ciudades = ciudades_analisis.head(8)
        fig = px.bar(x=top_ciudades['Total_Ventas'], y=top_ciudades.index,
                     orientation='h', title="Top 8 Ciudades por Volumen de Ventas",
                     labels={'x': 'Ventas ($)', 'y': 'Ciudad'},
                     color=top_ciudades['Total_Ventas'],
                     color_continuous_scale='Blues')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

        # Insights geográficos
        st.markdown("**🎯 Insights Geográficos:**")
        total_ventas = ciudades_analisis['Total_Ventas'].sum()

        # Top 3 ciudades
        for i, (ciudad, datos) in enumerate(ciudades_analisis.head(3).iterrows()):
            participacion = datos['Total_Ventas'] / total_ventas * 100
            st.markdown(f"""
            **{i+1}. {ciudad}:**
            - Ventas: ${datos['Total_Ventas']:,.0f} ({participacion:.1f}%)
            - {int(datos['Transacciones'])} transacciones
            - {int(datos['Clientes'])} clientes únicos
            """)

        # Concentración de mercado
        top3_concentracion = ciudades_analisis.head(
            3)['Total_Ventas'].sum() / total_ventas * 100
        st.markdown(f"""
        **📊 Concentración de Mercado:**
        - Top 3 ciudades representan **{top3_concentracion:.1f}%** del total
        - Cobertura geográfica: **{len(ciudades_analisis)} ciudades**
        - Ciudad líder: **{ciudades_analisis.index[0]}** con ${ciudades_analisis.iloc[0]['Total_Ventas']:,.0f}
        """)


def estadisticas_desc(df):
    st.markdown("### 📊 **Análisis Estadístico Avanzado**")
    st.markdown("---")

    variables = {
        'importe': 'Valor de Transacción ($)',
        'cantidad': 'Cantidad de Productos',
        'precio_unitario_venta': 'Precio Unitario ($)',
        'días_desde_alta': 'Antigüedad del Cliente (días)'
    }

    variable = st.selectbox("**Seleccionar variable para análisis detallado:**",
                            list(variables.keys()),
                            format_func=lambda x: variables[x])

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown(f"#### 📈 **Distribución de {variables[variable]}**")

        # Histograma mejorado
        fig = px.histogram(df, x=variable, nbins=30,
                           title=f"Distribución de Frecuencias - {variables[variable]}",
                           labels={
                               variable: variables[variable], 'count': 'Frecuencia'},
                           color_discrete_sequence=['#3498db'])
        fig.update_traces(marker_line_width=1, marker_line_color='white')
        fig.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

        # Box plot adicional
        fig_box = px.box(df, y=variable,
                         title=f"Análisis de Valores Atípicos - {variables[variable]}",
                         labels={variable: variables[variable]})
        fig_box.update_traces(marker_color='#e74c3c', line_color='#c0392b')
        st.plotly_chart(fig_box, use_container_width=True)

    with col2:
        st.markdown(f"#### 🔢 **Estadísticas de {variables[variable]}**")

        serie = df[variable]

        # Estadísticas descriptivas completas
        estadisticas = {
            "📊 Medidas de Tendencia Central": {
                "Media": f"{serie.mean():.2f}",
                "Mediana": f"{serie.median():.2f}",
                "Moda": f"{serie.mode().iloc[0]:.2f}" if not serie.mode().empty else "No única"
            },
            "📏 Medidas de Dispersión": {
                "Desviación Estándar": f"{serie.std():.2f}",
                "Varianza": f"{serie.var():.2f}",
                "Coef. Variación": f"{(serie.std()/serie.mean()*100):.1f}%"
            },
            "📐 Valores Extremos": {
                "Mínimo": f"{serie.min():.2f}",
                "Máximo": f"{serie.max():.2f}",
                "Rango": f"{serie.max() - serie.min():.2f}"
            },
            "📈 Forma de Distribución": {
                "Asimetría": f"{serie.skew():.3f}",
                "Curtosis": f"{serie.kurtosis():.3f}",
                "Q1 (25%)": f"{serie.quantile(0.25):.2f}",
                "Q3 (75%)": f"{serie.quantile(0.75):.2f}"
            }
        }

        for categoria, valores in estadisticas.items():
            st.markdown(f"**{categoria}:**")
            for stat, value in valores.items():
                st.markdown(f"• {stat}: {value}")
            st.markdown("")

        # Interpretación automática
        st.markdown("#### 🧠 **Interpretación Automática:**")

        if serie.skew() > 1:
            asimetria = "fuertemente sesgada a la derecha"
        elif serie.skew() > 0.5:
            asimetria = "moderadamente sesgada a la derecha"
        elif serie.skew() < -1:
            asimetria = "fuertemente sesgada a la izquierda"
        elif serie.skew() < -0.5:
            asimetria = "moderadamente sesgada a la izquierda"
        else:
            asimetria = "aproximadamente simétrica"

        cv = serie.std()/serie.mean()*100
        if cv < 15:
            variabilidad = "baja variabilidad"
        elif cv < 30:
            variabilidad = "variabilidad moderada"
        else:
            variabilidad = "alta variabilidad"

        st.markdown(f"""
        - **Distribución {asimetria}**
        - **{variabilidad}** ({cv:.1f}% coef. variación)
        - **Rango intercuartílico:** {serie.quantile(0.75) - serie.quantile(0.25):.2f}
        """)


def correlaciones(df):
    st.markdown("### 🔗 **Análisis de Correlaciones Avanzado**")
    st.markdown("---")

    variables = {
        'importe': 'Valor Transacción',
        'cantidad': 'Cantidad',
        'precio_unitario_venta': 'Precio Unitario',
        'días_desde_alta': 'Antigüedad Cliente',
        'año': 'Año',
        'mes': 'Mes',
        'trimestre': 'Trimestre'
    }

    variables_disponibles = [
        var for var in variables.keys() if var in df.columns]
    matriz = df[variables_disponibles].corr()

    col1, col2 = st.columns([3, 2])

    with col1:
        st.markdown("#### 🔥 **Matriz de Correlación Interactiva**")

        # Heatmap de correlaciones mejorado
        fig = px.imshow(matriz,
                        title="Matriz de Correlación entre Variables",
                        color_continuous_scale='RdBu_r',
                        aspect='auto',
                        text_auto=True)
        fig.update_layout(height=500)
        fig.update_traces(texttemplate='%{z:.2f}', textfont_size=12)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### 📈 **Interpretación de Correlaciones**")

        # Encontrar correlaciones significativas
        correlaciones_fuertes = []
        correlaciones_moderadas = []

        for i in range(len(matriz.columns)):
            for j in range(i+1, len(matriz.columns)):
                corr_value = matriz.iloc[i, j]
                var1, var2 = matriz.columns[i], matriz.columns[j]

                if abs(corr_value) > 0.7:
                    correlaciones_fuertes.append((var1, var2, corr_value))
                elif abs(corr_value) > 0.3:
                    correlaciones_moderadas.append((var1, var2, corr_value))

        st.markdown("**🔴 Correlaciones Fuertes (|r| > 0.7):**")
        if correlaciones_fuertes:
            for var1, var2, corr in correlaciones_fuertes:
                direccion = "positiva" if corr > 0 else "negativa"
                st.markdown(
                    f"• **{variables.get(var1, var1)}** ↔ **{variables.get(var2, var2)}**")
                st.markdown(f"  Correlación {direccion}: {corr:.3f}")
        else:
            st.markdown("No se encontraron correlaciones fuertes")

        st.markdown("**🟡 Correlaciones Moderadas (0.3 < |r| < 0.7):**")
        if correlaciones_moderadas:
            for var1, var2, corr in correlaciones_moderadas[:3]:
                direccion = "positiva" if corr > 0 else "negativa"
                st.markdown(
                    f"• **{variables.get(var1, var1)}** ↔ **{variables.get(var2, var2)}**")
                st.markdown(f"  Correlación {direccion}: {corr:.3f}")
        else:
            st.markdown("No se encontraron correlaciones moderadas")


def outliers(df):
    st.markdown("### 🎯 **Detección Avanzada de Valores Atípicos**")
    st.markdown("---")

    variables = {
        'importe': 'Valor de Transacción ($)',
        'cantidad': 'Cantidad de Productos',
        'precio_unitario_venta': 'Precio Unitario ($)'
    }

    variable = st.selectbox("**Seleccionar variable para análisis de outliers:**",
                            list(variables.keys()),
                            format_func=lambda x: variables[x])

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown(
            f"#### 📊 **Visualización de Outliers - {variables[variable]}**")

        # Box plot mejorado
        fig = px.box(df, y=variable,
                     title=f"Diagrama de Caja - {variables[variable]}",
                     labels={variable: variables[variable]})
        fig.update_traces(marker_color='#e74c3c', line_color='#c0392b')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown(f"#### 🔍 **Análisis Detallado de Outliers**")

        serie = df[variable]
        Q1, Q3 = serie.quantile(0.25), serie.quantile(0.75)
        IQR = Q3 - Q1
        limite_inferior = Q1 - 1.5 * IQR
        limite_superior = Q3 + 1.5 * IQR
        outliers_iqr = serie[(serie < limite_inferior) |
                             (serie > limite_superior)]

        z_scores = np.abs((serie - serie.mean()) / serie.std())
        outliers_z = serie[z_scores > 3]

        st.markdown("**📊 Métodos de Detección:**")
        st.markdown(f"""
        **🔸 Método IQR:**
        - Outliers: {len(outliers_iqr)} ({len(outliers_iqr)/len(serie)*100:.1f}%)
        - Rango normal: {limite_inferior:.2f} - {limite_superior:.2f}
        
        **🔸 Método Z-Score:**
        - Outliers: {len(outliers_z)} ({len(outliers_z)/len(serie)*100:.1f}%)
        - Criterio: |z| > 3
        
        **💡 Impacto:**
        {"Alto impacto en estadísticas" if len(outliers_iqr) > len(serie)*0.05 else "Impacto normal"}
        """)


def mostrar_datos_y_descarga(df, df_original):
    """Función para mostrar datos del dataset y opciones de descarga"""
    st.markdown("# 📥 **Exploración y Descarga de Datos**")
    st.markdown("---")

    # Información general del dataset
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("📊 Registros Filtrados", f"{len(df):,}")
    with col2:
        st.metric("💾 Registros Totales", f"{len(df_original):,}")
    with col3:
        st.metric("📋 Variables", f"{len(df.columns)}")
    with col4:
        porcentaje_filtrado = (len(df) / len(df_original)) * 100
        st.metric("🎯 % Datos Mostrados", f"{porcentaje_filtrado:.1f}%")

    # Vista previa de los datos
    st.markdown("### 👀 **Vista Previa de los Datos**")

    # Selector de número de filas a mostrar
    num_filas = st.selectbox(
        "Número de registros a mostrar:",
        [5, 10, 20, 50, 100],
        index=1
    )

    # Mostrar datos
    st.dataframe(
        df.head(num_filas),
        use_container_width=True,
        height=400
    )

    # Información detallada del dataset
    st.markdown("### 📊 **Información Detallada del Dataset**")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 📈 **Variables Numéricas**")
        vars_numericas = df.select_dtypes(
            include=['int64', 'float64']).columns.tolist()
        for var in vars_numericas[:10]:  # Mostrar las primeras 10
            st.markdown(f"• **{var}**")

    with col2:
        st.markdown("#### 📝 **Variables Categóricas**")
        vars_categoricas = df.select_dtypes(
            include=['object', 'bool']).columns.tolist()
        for var in vars_categoricas[:10]:  # Mostrar las primeras 10
            unique_vals = df[var].nunique()
            st.markdown(f"• **{var}** ({unique_vals} valores únicos)")

    # Estadísticas básicas
    if st.checkbox("📊 Mostrar estadísticas descriptivas"):
        st.markdown("#### 📊 **Estadísticas Descriptivas**")
        st.dataframe(df.describe(), use_container_width=True)

    # Valores nulos
    if st.checkbox("❓ Verificar valores nulos"):
        st.markdown("#### ❓ **Análisis de Valores Nulos**")
        nulos = df.isnull().sum()
        if nulos.sum() == 0:
            st.success("✅ No se encontraron valores nulos en el dataset")
        else:
            st.warning(f"⚠️ Se encontraron {nulos.sum()} valores nulos")
            st.dataframe(nulos[nulos > 0], use_container_width=True)

    # Sección de descarga
    st.markdown("---")
    st.markdown("### 💾 **Opciones de Descarga**")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 📊 **Datos Filtrados**")
        st.markdown(f"""
        - **Registros:** {len(df):,}
        - **Columnas:** {len(df.columns)}
        - **Período:** {df['fecha'].min().strftime('%d/%m/%Y')} al {df['fecha'].max().strftime('%d/%m/%Y')}
        - **Ventas totales:** ${df['importe'].sum():,.0f}
        """)

        # Botón de descarga filtrados
        csv_filtrado = df.to_csv(index=False, encoding='utf-8')
        st.download_button(
            label="📊 Descargar Datos Filtrados (CSV)",
            data=csv_filtrado,
            file_name=f"ventas_filtradas_{len(df)}_registros.csv",
            mime="text/csv",
            help="Descarga solo los datos visibles según filtros aplicados",
            use_container_width=True
        )

    with col2:
        st.markdown("#### 💾 **Dataset Completo**")
        st.markdown(f"""
        - **Registros:** {len(df_original):,}
        - **Columnas:** {len(df_original.columns)}
        - **Período:** {df_original['fecha'].min().strftime('%d/%m/%Y')} al {df_original['fecha'].max().strftime('%d/%m/%Y')}
        - **Ventas totales:** ${df_original['importe'].sum():,.0f}
        """)

        # Botón de descarga completo
        csv_completo = df_original.to_csv(index=False, encoding='utf-8')
        st.download_button(
            label="💾 Descargar Dataset Completo (CSV)",
            data=csv_completo,
            file_name="dataset_ventas_completo.csv",
            mime="text/csv",
            help="Descarga el dataset completo sin filtros (todos los registros)",
            use_container_width=True
        )

    # Información adicional
    st.markdown("---")
    st.markdown("### ℹ️ **Información del Archivo CSV**")
    st.info("""
    **Características del archivo CSV:**
    - ✅ **Codificación:** UTF-8 (compatible con Excel y otros programas)
    - ✅ **Separador:** Coma (,)
    - ✅ **Formato de fecha:** YYYY-MM-DD
    - ✅ **Decimales:** Punto (.) como separador decimal
    - ✅ **Sin índice:** El archivo no incluye números de fila adicionales
    
    **💡 Tip:** El archivo se puede abrir directamente en Excel, Google Sheets, o cualquier programa de análisis de datos.
    """)


def main():
    # Header principal con información del proyecto
    st.markdown("""
    # 📊 **Sistema de Análisis de Ventas Empresariales**
    ### 🎯 Dashboard Interactivo para la 2ª Demo Síncrona
    
    ---
    
    **📋 Objetivo del Proyecto:**
    Desarrollar un sistema integral de análisis de datos de ventas que permita obtener insights 
    accionables para la toma de decisiones empresariales, utilizando técnicas avanzadas de 
    ciencia de datos y visualización interactiva.
    
    **🔧 Tecnologías Utilizadas:** Python | Pandas | Plotly | Streamlit | Estadística Descriptiva
    
    **📊 Alcance del Análisis:** 6 meses de datos | $2.6M en ventas | 67 clientes | 95 productos
    """)

    df_original = cargar_datos()
    if df_original is None:
        st.stop()

    # Aplicar filtros interactivos
    df = crear_filtros_interactivos(df_original)

    if len(df) == 0:
        st.error(
            "❌ Los filtros aplicados no devuelven resultados. Ajusta los filtros.")
        st.stop()

    # Información del dataset filtrado en la parte superior
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.info(
            f"📅 **Período:** {df['fecha'].min().strftime('%m/%Y')} - {df['fecha'].max().strftime('%m/%Y')}")
    with col2:
        st.info(f"📊 **Registros:** {len(df):,} transacciones")
    with col3:
        st.info(f"🌍 **Cobertura:** {df['ciudad'].nunique()} ciudades")
    with col4:
        st.info(
            f"💼 **Categorías:** {df['categoria'].nunique()} líneas de negocio")
    with col5:
        # Botón de descarga rápida
        csv_rapido = df.to_csv(index=False, encoding='utf-8')
        st.download_button(
            label="💾 CSV",
            data=csv_rapido,
            file_name=f"ventas_datos_{len(df)}_registros.csv",
            mime="text/csv",
            help="Descarga rápida de los datos filtrados",
            use_container_width=True
        )

    st.sidebar.markdown("## 🧭 **Navegación del Dashboard**")
    st.sidebar.markdown("---")

    paginas = {
        "🏠 Resumen Ejecutivo": "Resumen",
        "📈 Evolución Temporal": "Temporal",
        "🏷️ Categorías y Ciudades": "Categorías",
        "📊 Análisis Estadístico": "Estadísticas",
        "🔗 Correlaciones": "Correlaciones",
        "🎯 Detección de Outliers": "Outliers",
        "📥 Datos y Descarga": "Datos"
    }

    pagina_seleccionada = st.sidebar.radio(
        "**Seleccionar análisis:**", list(paginas.keys()), key="navigation_radio")
    pagina = paginas[pagina_seleccionada]

    # Información del dataset en sidebar
    st.sidebar.markdown("---")
    st.sidebar.markdown("### � **Información del Dataset**")

    # Comparar datos originales vs filtrados
    if len(df) != len(df_original):
        st.sidebar.markdown(f"""
        **📈 Datos Originales:**
        - **Registros:** {len(df_original):,}
        - **Ventas totales:** ${df_original['importe'].sum():,.0f}
        
        **🎯 Datos Filtrados:**
        - **Registros:** {len(df):,} ({len(df)/len(df_original)*100:.1f}%)
        - **Ventas filtradas:** ${df['importe'].sum():,.0f}
        - **Impacto filtros:** {(1-len(df)/len(df_original))*100:.1f}% excluido
        """)
    else:
        st.sidebar.markdown(f"""
        **📈 Métricas Generales:**
        - **Registros totales:** {len(df):,}
        - **Período analizado:** {df['fecha'].min().strftime('%d/%m/%Y')} al {df['fecha'].max().strftime('%d/%m/%Y')}
        - **Total facturado:** ${df['importe'].sum():,.0f}
        - **Ticket promedio:** ${df['importe'].mean():,.0f}
        
        **🎯 Dimensiones del Negocio:**
        - **Clientes únicos:** {df['id_cliente'].nunique()}
        - **Productos activos:** {df['id_producto'].nunique()}
        - **Ciudades cubiertas:** {df['ciudad'].nunique()}
        - **Transacciones únicas:** {df['id_venta'].nunique()}
        """)

    # Descripción de cada sección
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📋 **Descripción de Secciones**")

    descripciones = {
        "🏠 Resumen Ejecutivo": "Vista general con KPIs principales y insights del negocio",
        "📈 Evolución Temporal": "Análisis de tendencias y patrones estacionales interactivos",
        "🏷️ Categorías y Ciudades": "Segmentación interactiva por productos y geografía",
        "📊 Análisis Estadístico": "Estadísticas descriptivas avanzadas con múltiples variables",
        "🔗 Correlaciones": "Relaciones entre variables del negocio con análisis automático",
        "🎯 Detección de Outliers": "Identificación avanzada de valores atípicos",
        "📥 Datos y Descarga": "Exploración del dataset y opciones de descarga en CSV"
    }

    st.sidebar.markdown(f"**{pagina_seleccionada}**")
    st.sidebar.markdown(f"*{descripciones[pagina_seleccionada]}*")

    # Botón para resetear filtros
    if st.sidebar.button("🔄 Resetear todos los filtros"):
        st.rerun()

    if pagina == "Resumen":
        crear_metricas(df)
        st.markdown("---")
        grafico_temporal(df)
        st.markdown("---")
        grafico_categorias(df)
    elif pagina == "Temporal":
        grafico_temporal(df)
    elif pagina == "Categorías":
        grafico_categorias(df)
    elif pagina == "Estadísticas":
        estadisticas_desc(df)
    elif pagina == "Correlaciones":
        correlaciones(df)
    elif pagina == "Outliers":
        outliers(df)
    elif pagina == "Datos":
        mostrar_datos_y_descarga(df, df_original)

    st.markdown("---")
    st.markdown("🚀 Desarrollado con GitHub Copilot")


if __name__ == "__main__":
    main()
