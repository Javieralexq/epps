import streamlit as st
import pandas as pd
import sqlite3
import datetime
from io import BytesIO

# Configuración de página
st.set_page_config(
    page_title="Control y Verificación de EPP e Implementos",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inicializar Base de Datos SQLite
def init_db():
    conn = sqlite3.connect("inspeccion_epp.db")
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS inspecciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha_registro TEXT,
            dni TEXT,
            nombre_trabajador TEXT,
            area_cargo TEXT,
            sede TEXT,
            item_id INTEGER,
            producto TEXT,
            unidad TEXT,
            marca_modelo TEXT,
            talla_medida TEXT,
            cantidad INTEGER,
            estado TEXT,
            observaciones TEXT,
            es_falta_grave INTEGER
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# Catálogo maestro de los 22 elementos
CATALOGO_EPP = [
    {"id": 1, "nombre": "GUANTES HIFLEX Ansell HYFLEX 11-840", "unidad": "UNID.", "tipo_talla": "guantes", "modelo": "HYFLEX 11-840", "marca": "Ansell"},
    {"id": 2, "nombre": "GUANTES MULTIFLEX CUT-5 Steelpro", "unidad": "UND.", "tipo_talla": "guantes", "modelo": "CUT-5", "marca": "Steelpro"},
    {"id": 3, "nombre": "Lentes de seguridad Steelpro Claros Turbine", "unidad": "UND.", "tipo_talla": "universal", "modelo": "Turbine", "marca": "Steelpro"},
    {"id": 4, "nombre": "Lentes de seguridad Steelpro Oscuros Turbine", "unidad": "UND.", "tipo_talla": "universal", "modelo": "Turbine", "marca": "Steelpro"},
    {"id": 5, "nombre": "Pantalón Drill c/doble cinta reflectiva azul (Tela TWIL)", "unidad": "UND.", "tipo_talla": "ropa", "modelo": "Industrial Twil", "marca": "Genérica/Seguridad"},
    {"id": 6, "nombre": "Pantalón Jean c/doble cinta reflectiva azul (Tela delgada)", "unidad": "UND.", "tipo_talla": "ropa", "modelo": "Jean Reforzado", "marca": "Genérica/Seguridad"},
    {"id": 7, "nombre": "Overol CH3M2 Drill Tecnología, Itlike C/Azul (M) c/logo", "unidad": "UNI.", "tipo_talla": "ropa", "modelo": "CH3M2", "marca": "Itlike"},
    {"id": 8, "nombre": "Camisa manga larga color azul", "unidad": "UND.", "tipo_talla": "ropa", "modelo": "Manga Larga", "marca": "Genérica"},
    {"id": 9, "nombre": "Polo Manga Larga con Cinta Reflectiva", "unidad": "UND.", "tipo_talla": "ropa", "modelo": "Reflectivo", "marca": "Genérica"},
    {"id": 10, "nombre": "CASCO + TAFILETE MSA V-GARD®", "unidad": "UNID.", "tipo_talla": "universal", "modelo": "V-GARD®", "marca": "MSA"},
    {"id": 11, "nombre": "CHALECO CON DOBLE CINTA REFLECTIVA", "unidad": "UNID.", "tipo_talla": "ropa", "modelo": "Alta Visibilidad", "marca": "Genérica"},
    {"id": 12, "nombre": "OREJERAS Peltor™ Orejera X4P51E 3M", "unidad": "UNID.", "tipo_talla": "universal", "modelo": "X4P51E", "marca": "3M Peltor™"},
    {"id": 13, "nombre": "CORTAVIENTO", "unidad": "UNID.", "tipo_talla": "universal", "modelo": "Protección Cuello/Cabeza", "marca": "Genérica"},
    {"id": 14, "nombre": "ZAPATO DIELÉCTRICO BATA PERFORMANCE 1-1", "unidad": "UND.", "tipo_talla": "zapatos", "modelo": "PERFORMANCE 1-1", "marca": "BATA"},
    {"id": 15, "nombre": "CASACA ELECTRODATA", "unidad": "UND.", "tipo_talla": "ropa", "modelo": "Corporativo/Térmico", "marca": "Electrodata"},
    {"id": 16, "nombre": "Barbiquejo Clute Universal", "unidad": "UND.", "tipo_talla": "universal", "modelo": "Elástico/Enganche", "marca": "CLUTE"},
    {"id": 17, "nombre": "Mascarillas KN95", "unidad": "UND.", "tipo_talla": "mascarilla", "modelo": "KN95", "marca": "Certificada"},
    {"id": 18, "nombre": "Tapón auditivo 1100 3M", "unidad": "PAR", "tipo_talla": "universal", "modelo": "1100", "marca": "3M"},
    {"id": 19, "nombre": "Bloqueador solar Dermosol FPS100", "unidad": "UND.", "tipo_talla": "universal", "modelo": "FPS100", "marca": "Dermosol"},
    {"id": 20, "nombre": "Linterna para cabeza SKU: E40XA77 300 lúmenes", "unidad": "UND.", "tipo_talla": "universal", "modelo": "SKU: E40XA77 300 lm", "marca": "Energizer"},
    {"id": 21, "nombre": "Pilas AAA", "unidad": "PARES", "tipo_talla": "universal", "modelo": "Alcalinas AAA", "marca": "DURACELL"},
    {"id": 22, "nombre": "CANDADO DE BLOQUEO LOTO 38mm", "unidad": "UND.", "tipo_talla": "universal", "modelo": "38mm BD-G07 Naranja", "marca": "BOZZYS / LOTO"}
]

# Estilos CSS personalizados
st.markdown('''
<style>
    .main-header {
        background: linear-gradient(135deg, #1e3a8a 0%, #0f172a 100%);
        padding: 24px;
        border-radius: 12px;
        color: white;
        text-align: center;
        margin-bottom: 20px;
    }
    .metric-box {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 12px;
        text-align: center;
    }
    .badge-grave {
        background-color: #fee2e2;
        color: #991b1b;
        padding: 4px 8px;
        border-radius: 4px;
        font-weight: bold;
    }
    .badge-ok {
        background-color: #dcfce7;
        color: #166534;
        padding: 4px 8px;
        border-radius: 4px;
        font-weight: bold;
    }
</style>
''', unsafe_allow_html=True)

# Navegación
menu = st.sidebar.radio(
    "📌 Módulos del Sistema:",
    ["📋 Formulario de Inspección", "📊 Dashboard & Métricas", "📥 Descargar Registros (Excel / Sheets)"]
)

if menu == "📋 Formulario de Inspección":
    # Carátula y Presentación
    st.markdown('''
    <div class="main-header">
        <h1>🛡️ SISTEMA DE CONTROL Y DOTACIÓN DE EPP</h1>
        <p style="font-size: 1.1em; opacity: 0.9;">Declaración Jurada y Checklist de Seguridad y Salud en el Trabajo</p>
        <div style="margin-top: 10px; background: rgba(239, 68, 68, 0.25); border: 1px solid #ef4444; padding: 10px; border-radius: 8px;">
            ⚠️ <strong>AVISO DE SEGURIDAD OBLIGATORIA:</strong> El incumplimiento del uso, ausencia o deterioro de cualquiera de estos 22 elementos constituye una <strong>FALTA MUY GRAVE</strong> según el Reglamento Interno de SST.
        </div>
    </div>
    ''', unsafe_allow_html=True)

    with st.form("form_epp"):
        st.subheader("1. 👤 Identificación del Trabajador")
        c1, c2, c3 = st.columns(3)
        with c1:
            dni = st.text_input("DNI / Documento de Identidad (*)", placeholder="Ej. 72345678")
            fecha = st.date_input("Fecha de Inspección", value=datetime.date.today())
        with c2:
            nombre = st.text_input("Apellidos y Nombres Completos (*)", placeholder="Ej. Juan Pérez Quispe")
            area = st.text_input("Área / Puesto de Trabajo (*)", placeholder="Ej. Técnico de Operaciones")
        with c3:
            sede = st.text_input("Sede / Frente de Trabajo (*)", placeholder="Ej. Planta Central / Mina")
            supervisor = st.text_input("Supervisor Directo / SST", placeholder="Ej. Ing. Carlos Ramos")

        st.markdown("---")
        st.subheader("2. 🧰 Verificación de los 22 Elementos de Protección")
        st.caption("Revise cada uno de los elementos requeridos. Seleccione la talla/medida correspondiente, la cantidad física y el estado actual.")

        respuestas = []

        for item in CATALOGO_EPP:
            st.markdown(f"#### **Item {item['id']}: {item['nombre']}**")
            col_info, col_talla, col_cant, col_estado, col_obs = st.columns([3, 2, 1.2, 2, 2.5])
            
            with col_info:
                st.write(f"**Marca:** {item['marca']} | **Modelo:** {item['modelo']}")
                st.write(f"**Unidad:** `{item['unidad']}`")

            with col_talla:
                talla_final = "Universal"
                if item["tipo_talla"] == "guantes":
                    talla_sel = st.selectbox(f"Talla (Item {item['id']})", ["8", "9", "10", "Otro"], key=f"talla_{item['id']}")
                    if talla_sel == "Otro":
                        talla_final = st.text_input(f"Especificar Talla (Item {item['id']})", key=f"otro_talla_{item['id']}")
                    else:
                        talla_final = talla_sel
                elif item["tipo_talla"] == "zapatos":
                    talla_sel = st.selectbox(f"Talla Calzado (Item {item['id']})", ["39", "40", "41", "Otro"], key=f"talla_{item['id']}")
                    if talla_sel == "Otro":
                        talla_final = st.text_input(f"Especificar Talla (Item {item['id']})", key=f"otro_talla_{item['id']}")
                    else:
                        talla_final = talla_sel
                elif item["tipo_talla"] == "mascarilla":
                    talla_sel = st.selectbox(f"Talla Mascarilla (Item {item['id']})", ["S", "M", "L", "Otro"], key=f"talla_{item['id']}")
                    if talla_sel == "Otro":
                        talla_final = st.text_input(f"Especificar Talla (Item {item['id']})", key=f"otro_talla_{item['id']}")
                    else:
                        talla_final = talla_sel
                elif item["tipo_talla"] == "ropa":
                    talla_sel = st.selectbox(f"Talla Prenda (Item {item['id']})", ["M", "L", "XL", "Otro"], key=f"talla_{item['id']}")
                    if talla_sel == "Otro":
                        talla_final = st.text_input(f"Especificar Talla (Item {item['id']})", key=f"otro_talla_{item['id']}")
                    else:
                        talla_final = talla_sel
                else:
                    st.text_input(f"Medida (Item {item['id']})", value="Universal", disabled=True, key=f"univ_{item['id']}")
                    talla_final = "Universal"

            with col_cant:
                cant = st.number_input(f"Cant. (Item {item['id']})", min_value=0, max_value=50, value=1, step=1, key=f"cant_{item['id']}")

            with col_estado:
                estado = st.selectbox(
                    f"Estado (Item {item['id']})",
                    ["Operativo / Conforme", "Deteriorado / Requiere Cambio", "Ausente / Falta (FALTA GRAVE)", "No Aplica por Puesto"],
                    key=f"estado_{item['id']}"
                )

            with col_obs:
                obs = st.text_input(f"Observación (Item {item['id']})", placeholder="Motivo de desgaste, cambio, etc.", key=f"obs_{item['id']}")

            es_grave = 1 if ("Deteriorado" in estado or "Ausente" in estado) else 0

            respuestas.append({
                "item_id": item["id"],
                "producto": item["nombre"],
                "unidad": item["unidad"],
                "marca_modelo": f"{item['marca']} - {item['modelo']}",
                "talla_medida": talla_final if talla_final else "No especificada",
                "cantidad": cant,
                "estado": estado,
                "observaciones": obs,
                "es_falta_grave": es_grave
            })
            st.markdown("<hr style='margin: 8px 0; border: none; border-top: 1px dashed #cbd5e1;'>", unsafe_allow_html=True)

        enviado = st.form_submit_button("📤 Registrar y Enviar Declaración de EPP", use_container_width=True)

    if enviado:
        if not dni or not nombre:
            st.error("❌ Por favor complete obligatoriamente el DNI y Nombre Completo del trabajador.")
        else:
            conn = sqlite3.connect("inspeccion_epp.db")
            c = conn.cursor()
            fecha_str = fecha.strftime("%Y-%m-%d %H:%M:%S")
            
            for r in respuestas:
                c.execute('''
                    INSERT INTO inspecciones 
                    (fecha_registro, dni, nombre_trabajador, area_cargo, sede, item_id, producto, unidad, marca_modelo, talla_medida, cantidad, estado, observaciones, es_falta_grave)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    fecha_str, dni, nombre, area, sede, r["item_id"], r["producto"], r["unidad"], r["marca_modelo"], r["talla_medida"], r["cantidad"], r["estado"], r["observaciones"], r["es_falta_grave"]
                ))
            conn.commit()
            conn.close()

            # Resumen y Agradecimiento
            total_items = len(respuestas)
            conformes = sum(1 for r in respuestas if "Conforme" in r["estado"])
            deteriorados = sum(1 for r in respuestas if "Deteriorado" in r["estado"])
            ausentes = sum(1 for r in respuestas if "Ausente" in r["estado"])
            faltas_totales = deteriorados + ausentes

            st.balloons()
            st.success("✅ ¡Registro completado exitosamente en la base de datos!")
            
            st.markdown(f'''
            <div style="background-color: #f0fdf4; border: 2px solid #22c55e; border-radius: 12px; padding: 24px; margin-top: 15px;">
                <h2 style="color: #15803d; margin-top: 0;">🎉 ¡Muchas gracias, {nombre}!</h2>
                <p style="font-size: 1.1em; color: #166534;">
                    Su reporte de verificación de EPP ha sido procesado de manera satisfactoria. Mantener sus implementos de seguridad en regla protege su vida y la de sus compañeros de trabajo.
                </p>
                <div style="display: flex; gap: 15px; margin-top: 15px; flex-wrap: wrap;">
                    <div style="background: white; padding: 12px 20px; border-radius: 8px; border: 1px solid #bbf7d0;">
                        <strong>📦 Total Evaluados:</strong> {total_items}
                    </div>
                    <div style="background: white; padding: 12px 20px; border-radius: 8px; border: 1px solid #bbf7d0; color: #15803d;">
                        <strong>✔️ Conformes:</strong> {conformes}
                    </div>
                    <div style="background: white; padding: 12px 20px; border-radius: 8px; border: 1px solid #fed7aa; color: #c2410c;">
                        <strong>⚠️ Deteriorados:</strong> {deteriorados}
                    </div>
                    <div style="background: white; padding: 12px 20px; border-radius: 8px; border: 1px solid #fecaca; color: #b91c1c;">
                        <strong>🚨 Faltantes (Grave):</strong> {ausentes}
                    </div>
                </div>
            </div>
            ''', unsafe_allow_html=True)

elif menu == "📊 Dashboard & Métricas":
    st.title("📊 Panel de Control y Monitoreo de EPP")
    conn = sqlite3.connect("inspeccion_epp.db")
    df = pd.read_sql_query("SELECT * FROM inspecciones", conn)
    conn.close()

    if df.empty:
        st.info("ℹ️ Aún no hay registros de inspección en la base de datos.")
    else:
        kpi1, kpi2, kpi3, kpi4 = st.columns(4)
        total_evaluaciones = df["dni"].nunique()
        total_items_insp = len(df)
        total_conformes = len(df[df["estado"].str.contains("Conforme", na=False)])
        total_faltas = len(df[df["es_falta_grave"] == 1])

        kpi1.metric("👷 Trabajadores Evaluados", total_evaluaciones)
        kpi2.metric("📋 Items Inspeccionados", total_items_insp)
        kpi3.metric("✅ Conformes", f"{total_conformes} ({(total_conformes/total_items_insp*100):.1f}%)" if total_items_insp > 0 else "0")
        kpi4.metric("🚨 Faltas Graves Detectadas", total_faltas)

        st.subheader("⚠️ Alertas de Faltas Graves (Deteriorados / Ausentes)")
        faltas_df = df[df["es_falta_grave"] == 1][["fecha_registro", "dni", "nombre_trabajador", "area_cargo", "producto", "talla_medida", "estado", "observaciones"]]
        if not faltas_df.empty:
            st.dataframe(faltas_df, use_container_width=True)
        else:
            st.success("🎉 No se registran faltas graves actualmente.")

elif menu == "📥 Descargar Registros (Excel / Sheets)":
    st.title("📥 Exportación y Sincronización")
    st.write("Exporte los datos recopilados para abrirlos en **Google Sheets** o **Microsoft Excel**.")

    conn = sqlite3.connect("inspeccion_epp.db")
    df = pd.read_sql_query("SELECT * FROM inspecciones", conn)
    conn.close()

    if df.empty:
        st.warning("No hay datos disponibles para descargar.")
    else:
        st.dataframe(df.head(10), use_container_width=True)
        
        # Generar archivo Excel
        buffer = BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name="Control_EPP")
        buffer.seek(0)

        st.download_button(
            label="📊 Descargar como Excel (.xlsx) / Compatible con Google Sheets",
            data=buffer,
            file_name=f"Reporte_Control_EPP_{datetime.date.today().strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

        csv_data = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📄 Descargar como CSV (Importable en Google Sheets)",
            data=csv_data,
            file_name=f"Reporte_Control_EPP_{datetime.date.today().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )
