import os
import sys
import pandas as pd
import plotly.express as px
print("✅ Iniciando Aurelion...")
from rich.console import Console
from rich.markdown import Markdown

console = Console()

# Importar Dash solo si se va a usar (para evitar carga innecesaria)
def iniciar_dashboard():
    try:
        from dash import Dash, html, dcc, Input, Output
        import dash_bootstrap_components as dbc
    except ImportError as e:
        console.print(f"[red]⚠️  Falta una dependencia para el dashboard: {e}")
        console.print("[yellow]Ejecuta: pip install dash dash-bootstrap-components plotly pandas")
        input("\nPresiona Enter para volver...")
        return

    try:
        # Cargar datos
        df = pd.read_csv("df_aurelion.csv", thousands='.', decimal=',')

        # Limpieza de columnas (ajustar nombres si es necesario)
        df['precio_unitario_venta'] = df[' precio_unitario_venta'].str.replace(r'[^\d,]', '', regex=True).str.replace(',', '.').astype(float)
        df['importe_vendido'] = df[' importe_vendido'].str.replace(r'[^\d,]', '', regex=True).str.replace(',', '.').astype(float)

        # Fechas
        df['fecha_venta'] = pd.to_datetime(df['fecha_venta'], format='%m/%d/%Y')
        df['Fecha_alta.Cliente'] = pd.to_datetime(df['Fecha_alta.Cliente'], format='%m/%d/%Y')

        # App
        app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
        server = app.server

        app.layout = dbc.Container([
            html.H1("📊 Dashboard de Ventas - Tienda Aurelion", className="text-center my-4"),

            # Filtros
            dbc.Row([
                dbc.Col([
                    dcc.DatePickerRange(
                        id='date-range',
                        start_date=df['fecha_venta'].min(),
                        end_date=df['fecha_venta'].max(),
                        display_format='DD/MM/YYYY'
                    )
                ], width=4),
                dbc.Col([
                    dcc.Dropdown(
                        id='ciudad-filter',
                        options=[{'label': c, 'value': c} for c in df['Ciudad_Cliente'].unique()],
                        multi=True,
                        placeholder="Filtrar por ciudad"
                    )
                ], width=4),
                dbc.Col([
                    dcc.Dropdown(
                        id='categoria-filter',
                        options=[{'label': cat, 'value': cat} for cat in df['categoria_CORREGIDAS'].unique()],
                        multi=True,
                        placeholder="Filtrar por categoría"
                    )
                ], width=4),
            ], className="mb-4"),

            # KPIs
            dbc.Row([
                dbc.Col(dbc.Card([dbc.CardBody([html.H5("Total Ventas"), html.H3(id="total-ventas")])]), width=3),
                dbc.Col(dbc.Card([dbc.CardBody([html.H5("Transacciones"), html.H3(id="total-transacciones")])]), width=3),
                dbc.Col(dbc.Card([dbc.CardBody([html.H5("Clientes Únicos"), html.H3(id="total-clientes")])]), width=3),
                dbc.Col(dbc.Card([dbc.CardBody([html.H5("Productos Únicos"), html.H3(id="total-productos")])]), width=3),
            ], className="mb-4"),

            # Gráficos principales
            dbc.Row([
                dbc.Col(dcc.Graph(id='ventas-mensuales'), width=6),
                dbc.Col(dcc.Graph(id='ventas-ciudad'), width=6),
            ], className="mb-4"),

            dbc.Row([
                dbc.Col(dcc.Graph(id='ventas-categoria'), width=6),
                dbc.Col(dcc.Graph(id='top-productos'), width=6),
            ], className="mb-4"),

            dbc.Row([
                dbc.Col(dcc.Graph(id='medios-pago'), width=6),
                dbc.Col(dcc.Graph(id='boxplot-ventas'), width=6), # 👇 NUEVO: Boxplot
            ], className="mb-4"),
                        
        ], fluid=True)

        @app.callback(
            [Output('total-ventas', 'children'),
             Output('total-transacciones', 'children'),
             Output('total-clientes', 'children'),
             Output('total-productos', 'children'),
             Output('ventas-mensuales', 'figure'),
             Output('ventas-ciudad', 'figure'),
             Output('ventas-categoria', 'figure'),
             Output('top-productos', 'figure'),
             Output('medios-pago', 'figure'),
             Output('boxplot-ventas', 'figure')],  # 👈 Nueva salida
            [Input('date-range', 'start_date'),
             Input('date-range', 'end_date'),
             Input('ciudad-filter', 'value'),
             Input('categoria-filter', 'value')]
        )
        def update_dashboard(start_date, end_date, ciudades, categorias):
            dff = df.copy()
            dff = dff[(dff['fecha_venta'] >= start_date) & (dff['fecha_venta'] <= end_date)]
            if ciudades:
                dff = dff[dff['Ciudad_Cliente'].isin(ciudades)]
            if categorias:
                dff = dff[dff['categoria_CORREGIDAS'].isin(categorias)]

            # KPIs
            total_ventas = f"${dff['importe_vendido'].sum():,.0f}".replace(',', '.')
            total_trans = dff['id_venta'].nunique()
            total_clientes = dff['id_cliente'].nunique()
            total_prods = dff['id_producto'].nunique()

            # Gráfico: Ventas mensuales
            dff['mes'] = dff['fecha_venta'].dt.to_period('M').astype(str)
            ventas_mensuales = dff.groupby('mes')['importe_vendido'].sum().reset_index()
            fig1 = px.line(ventas_mensuales, x='mes', y='importe_vendido', title="Ventas Mensuales", markers=True)

            # Ventas por ciudad
            fig2 = px.bar(
                dff.groupby('Ciudad_Cliente')['importe_vendido'].sum().reset_index(),
                x='Ciudad_Cliente', y='importe_vendido',
                title="Ventas por Ciudad"
            )

            # Ventas por categoría (pie)
            fig3 = px.pie(
                dff, names='categoria_CORREGIDAS', values='importe_vendido',
                title="Ventas por Categoría"
            )

            # Top 10 productos
            top_prod = dff.groupby('Nombre_producto')['importe_vendido'].sum().nlargest(10).reset_index()
            fig4 = px.bar(
                top_prod, x='importe_vendido', y='Nombre_producto', orientation='h',
                title="Top 10 Productos por Ingresos"
            )

            # Medios de pago
            fig5 = px.pie(
                dff, names='medio_pago', values='importe_vendido',
                title="Distribución por Medio de Pago"
            )

            # 👇 NUEVO: Boxplot por categoría
            fig6 = px.box(
                dff,
                x='categoria_CORREGIDAS',
                y='importe_vendido',
                title="Distribución de Ventas por Categoría (Boxplot)",
                labels={'importe_vendido': 'Importe Vendido ($)', 'categoria_CORREGIDAS': 'Categoría'}
            )
            fig6.update_layout(xaxis_tickangle=-45)

            return total_ventas, total_trans, total_clientes, total_prods, fig1, fig2, fig3, fig4, fig5, fig6

        console.print("\n🚀 Iniciando Dashboard en http://127.0.0.1:8050\n")
        console.print("💡 Presiona CTRL+C en esta terminal para detener el servidor.\n")
        app.run(debug=False, host="127.0.0.1", port=8050)

    except FileNotFoundError:
        console.print("[red]❌ No se encuentra el archivo 'df_aurelion.csv'.")
        input("\nPresiona Enter para volver al menú...")
    except Exception as e:
        console.print(f"[red]Error al iniciar el dashboard: {e}")
        input("\nPresiona Enter para volver...")


# === Funciones de la CLI (tu primer script) ===

PROJECT_PATH = os.getcwd()
RESUMEN_NOMBRE = "RESUMEN_PROYECTO"

def listar_archivos_md():
    return [f for f in os.listdir(PROJECT_PATH) if f.endswith('.md')]

def mostrar_archivo(path):
    console.clear()
    console.rule(f"[bold cyan]📄 {os.path.basename(path)}")
    try:
        with open(path, "r", encoding="utf-8") as f:
            console.print(Markdown(f.read()))
    except Exception as e:
        console.print(f"[red]Error al leer {path}: {e}")
    input("\nPresiona Enter para volver al menú...")

def buscar_en_archivos(palabra):
    resultados = []
    for archivo in listar_archivos_md():
        try:
            with open(archivo, "r", encoding="utf-8") as f:
                if palabra.lower() in f.read().lower():
                    resultados.append(archivo)
        except:
            pass
    return resultados

def exportar_resumen():
    resumen = "# 🚀 Resumen Ejecutivo del Proyecto *Aurelion IA*\n\n"
    resumen += "Este documento reúne los principales puntos de cada componente del proyecto...\n\n"

    for archivo in listar_archivos_md():
        try:
            with open(archivo, "r", encoding="utf-8") as f:
                lineas = f.readlines()
        except:
            lineas = []

        resumen += f"\n## 📄 {archivo}\n\n"
        agregado = False
        for linea in lineas:
            s = linea.strip()
            if s and not s.startswith("#") and len(s) > 40:
                resumen += f"✅ {s}\n"
                agregado = True
                break
        if not agregado:
            resumen += "⚠️ Sin contenido destacable.\n"

    resumen += "\n---\n\n🧠 Resumen generado automáticamente."

    with open(f"{RESUMEN_NOMBRE}.md", "w", encoding="utf-8") as f:
        f.write(resumen)

    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import A4
        pdf = canvas.Canvas(f"{RESUMEN_NOMBRE}.pdf", pagesize=A4)
        y = 800
        for linea in resumen.split("\n"):
            if y < 50:
                pdf.showPage()
                y = 800
            pdf.drawString(40, y, linea[:90])
            y -= 14
        pdf.save()
    except ImportError:
        console.print("[yellow]PDF no generado: instala 'reportlab' para exportar en PDF.")

    console.print(f"\n✅ '{RESUMEN_NOMBRE}.md' generado.")
    input("\nPresiona Enter para volver...")


def menu_cli():
    while True:
        console.clear()
        console.rule("[bold green]🤖 CONSULTOR DEL PROYECTO AURELION")
        console.print("[bold yellow]Selecciona una opción:\n")

        archivos = listar_archivos_md()
        for i, archivo in enumerate(archivos, start=1):
            console.print(f"[cyan]{i}.[/cyan] {archivo}")

        console.print("\n[b]B.[/b] Buscar palabra clave")
        console.print("[b]R.[/b] Exportar resumen automático")
        console.print("[b]V.[/b] Volver al menú principal")
        console.print("[b]S.[/b] Salir\n")

        eleccion = input("👉 Opción: ").strip()

        if eleccion.lower() == 's':
            console.print("\n👋 ¡Hasta luego!")
            sys.exit()
        elif eleccion.lower() == 'v':
            break
        elif eleccion.lower() == 'b':
            palabra = input("🔍 Palabra: ").strip()
            if palabra:
                res = buscar_en_archivos(palabra)
                console.print(f"\n✅ Encontrado en: {', '.join(res)}" if res else "\n❌ No encontrado.")
            input("\nPresiona Enter...")
        elif eleccion.lower() == 'r':
            exportar_resumen()
        elif eleccion.isdigit() and 1 <= int(eleccion) <= len(archivos):
            mostrar_archivo(archivos[int(eleccion) - 1])
        else:
            console.print("[red]Opción inválida.")
            input()


# === Menú principal unificado ===

def menu_principal():
    while True:
        console.clear()
        console.rule("[bold purple]🌟 AURELION: Sistema Integrado")
        console.print("\n[bold yellow]Elige un modo de trabajo:\n")
        console.print("[1] 📚 Modo Documentación (navegar .md)")
        console.print("[2] 📊 Modo Dashboard (visualizar datos)")
        console.print("[3] ❌ Salir\n")

        opcion = input("👉 Opción: ").strip()

        if opcion == '1':
            menu_cli()
        elif opcion == '2':
            iniciar_dashboard()
        elif opcion == '3':
            console.print("\n👋 ¡Hasta pronto!")
            break
        else:
            console.print("[red]Opción no válida. Intenta de nuevo.")
            input()

if __name__ == "__main__":
    try:
        menu_principal()
    except Exception as e:
        print("💥 ERROR FATAL:", str(e))
        import traceback
        traceback.print_exc()
        input("\nPresiona Enter para salir...")