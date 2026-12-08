import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

# Configuración de página
st.set_page_config(page_title="Portal Escolar Cloud", page_icon="🎓", layout="centered")

# Conexión y creación de base de datos SQLite ligera
conn = sqlite3.connect("escolar.db", check_same_thread=False)
c = conn.cursor()

c.execute("""
    CREATE TABLE IF NOT EXISTS asistencias (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        alumno TEXT,
        fecha TEXT,
        estado TEXT
    )
""")
conn.commit()

# Datos iniciales de calificaciones
calificaciones_data = [
    {"Matrícula": "202601", "Alumno": "Ana López", "Materia": "Gestión en la Nube", "Calificación": 9.5},
    {"Matrícula": "202601", "Alumno": "Ana López", "Materia": "Bases de Datos", "Calificación": 9.0},
    {"Matrícula": "202602", "Alumno": "Carlos Ruiz", "Materia": "Gestión en la Nube", "Calificación": 8.5},
    {"Matrícula": "202602", "Alumno": "Carlos Ruiz", "Materia": "Bases de Datos", "Calificación": 8.0},
]
df_calif = pd.DataFrame(calificaciones_data)

# --- MÓDULO 1: INICIO DE SESIÓN ---
st.sidebar.title("🔐 Acceso al Sistema")
rol = st.sidebar.selectbox("Selecciona tu rol:", ["Alumno", "Profesor"])
usuario = st.sidebar.text_input("Nombre de usuario:", value="Ana López" if rol == "Alumno" else "Prof. Martínez")

st.title("🎓 Sistema de Control Escolar en la Nube")
st.caption(f"Sesión iniciada como: **{rol}** ({usuario})")
st.divider()

# Menú de navegación
opcion = st.radio("Selecciona un módulo:", [
    "📊 Consulta de Calificaciones",
    "📝 Registro de Asistencias",
    "📄 Descarga de Constancia"
], horizontal=True)

# --- MÓDULO 2: CONSULTA DE CALIFICACIONES ---
if opcion == "📊 Consulta de Calificaciones":
    st.subheader("Consulta de Calificaciones y Promedios")
    if rol == "Alumno":
        filtro = df_calif[df_calif["Alumno"].str.contains(usuario, case=False, na=False)]
        if not filtro.empty:
            st.dataframe(filtro, use_container_width=True)
            st.metric("Promedio General", f"{filtro['Calificación'].mean():.2f}")
        else:
            st.warning("No se encontraron materias para este alumno. Prueba con 'Ana López' o 'Carlos Ruiz'.")
    else:
        st.dataframe(df_calif, use_container_width=True)
        st.metric("Promedio Grupal", f"{df_calif['Calificación'].mean():.2f}")

# --- MÓDULO 3: REGISTRO DE ASISTENCIAS ---
elif opcion == "📝 Registro de Asistencias":
    st.subheader("Control de Asistencias (Base de Datos SQLite)")
    if rol == "Profesor":
        with st.form("form_asistencia"):
            alumno_sel = st.selectbox("Alumno:", ["Ana López", "Carlos Ruiz", "Sofía Méndez"])
            fecha_sel = st.date_input("Fecha:", value=date.today())
            estado_sel = st.selectbox("Estado:", ["Asistencia", "Retardo", "Falta"])
            guardar = st.form_submit_button("Guardar en Base de Datos")
            if guardar:
                c.execute("INSERT INTO asistencias (alumno, fecha, estado) VALUES (?, ?, ?)",
                          (alumno_sel, str(fecha_sel), estado_sel))
                conn.commit()
                st.success(f"Registro guardado para {alumno_sel}.")
    else:
        st.info("Vista de lectura. Cambia tu rol a 'Profesor' en la barra lateral para registrar asistencias.")

    df_asist = pd.read_sql_query("SELECT alumno AS Alumno, fecha AS Fecha, estado AS Estado FROM asistencias", conn)
    st.dataframe(df_asist, use_container_width=True)

# --- MÓDULO 4: DESCARGA DE DOCUMENTOS ---
elif opcion == "📄 Descarga de Constancia":
    st.subheader("Generación y Descarga de Constancia")
    texto_constancia = f"""CONSTANCIA DE ESTUDIOS DIGITAL
-----------------------------------------
Por medio de la presente se hace constar que el usuario:
Nombre: {usuario}
Rol registrado: {rol}
Fecha de emisión: {date.today()}
Estado: Activo en el semestre en curso.
-----------------------------------------
Generado automáticamente desde Portal Escolar Cloud.
"""
    st.text_area("Vista previa del documento:", texto_constancia, height=180)
    st.download_button(
        label="⬇️ Descargar Constancia (.txt)",
        data=texto_constancia,
        file_name=f"constancia_{usuario.replace(' ', '_')}.txt",
        mime="text/plain"
    )
