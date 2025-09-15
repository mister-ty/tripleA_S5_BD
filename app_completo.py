import streamlit as st
import pandas as pd
from datetime import datetime
import re

st.set_page_config(
    page_title="SQL Avanzado - Semana 5",
    page_icon="🗄️",
    layout="wide",
    initial_sidebar_state="expanded"
)

def inicializar_estado():
    if 'ejercicios_completados' not in st.session_state:
        st.session_state.ejercicios_completados = [False] * 10
    
    if 'practica_completada' not in st.session_state:
        st.session_state.practica_completada = [False] * 6
    
    if 'modo_docente' not in st.session_state:
        st.session_state.modo_docente = False
    
    if 'progreso_teoria' not in st.session_state:
        st.session_state.progreso_teoria = {
            'revise_teoria': False,
            'complete_ejercicios': False,
            'hice_practica': False
        }
    
    if 'codigo_sandbox' not in st.session_state:
        st.session_state.codigo_sandbox = "-- Escribe tu consulta SQL aquí\n"

inicializar_estado()

# Esquema SQL 
SCHEMA_SQL = """-- schema.sql - Esquema completo de la base de datos universitaria
-- Base de Datos I - Semana 5

-- Tabla de departamentos
CREATE TABLE departamento (
    departamento_id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    edificio VARCHAR(50),
    presupuesto NUMERIC(12,2) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de profesores
CREATE TABLE profesor (
    profesor_id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    telefono VARCHAR(20),
    departamento_id INT REFERENCES departamento(departamento_id),
    fecha_contratacion DATE DEFAULT CURRENT_DATE,
    salario NUMERIC(10,2),
    oficina VARCHAR(20)
);

-- Tabla de alumnos
CREATE TABLE alumno (
    alumno_id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    telefono VARCHAR(20),
    fecha_nacimiento DATE,
    ciudad VARCHAR(50),
    estado VARCHAR(50),
    codigo_postal VARCHAR(10),
    fecha_ingreso DATE DEFAULT CURRENT_DATE,
    departamento_id INT REFERENCES departamento(departamento_id),
    gpa NUMERIC(3,2) DEFAULT 0.00 CHECK (gpa >= 0 AND gpa <= 5.00),
    estado_alumno VARCHAR(20) DEFAULT 'activo' CHECK (estado_alumno IN ('activo', 'inactivo', 'graduado', 'suspendido'))
);

-- Tabla de cursos
CREATE TABLE curso (
    curso_id SERIAL PRIMARY KEY,
    codigo VARCHAR(20) UNIQUE NOT NULL,
    nombre VARCHAR(200) NOT NULL,
    descripcion TEXT,
    creditos INT NOT NULL CHECK (creditos BETWEEN 1 AND 6),
    departamento_id INT REFERENCES departamento(departamento_id),
    profesor_id INT REFERENCES profesor(profesor_id),
    max_estudiantes INT DEFAULT 30,
    semestre VARCHAR(20),
    año INT CHECK (año >= 2020 AND año <= 2030)
);

-- Tabla de inscripciones
CREATE TABLE inscripcion (
    inscripcion_id SERIAL PRIMARY KEY,
    alumno_id INT NOT NULL REFERENCES alumno(alumno_id) ON DELETE CASCADE,
    curso_id INT NOT NULL REFERENCES curso(curso_id),
    fecha DATE DEFAULT CURRENT_DATE,
    calificacion NUMERIC(3,2) CHECK (calificacion >= 0 AND calificacion <= 5),
    estado VARCHAR(20) DEFAULT 'inscrito' CHECK (estado IN ('inscrito', 'completado', 'retirado', 'reprobado')),
    UNIQUE(alumno_id, curso_id)
);

-- Índices para optimización
CREATE INDEX idx_alumno_email ON alumno(email);
CREATE INDEX idx_alumno_departamento ON alumno(departamento_id);
CREATE INDEX idx_inscripcion_alumno ON inscripcion(alumno_id);
CREATE INDEX idx_inscripcion_curso ON inscripcion(curso_id);
CREATE INDEX idx_curso_departamento ON curso(departamento_id);

-- Datos de ejemplo
INSERT INTO departamento (nombre, edificio, presupuesto) VALUES
('Ingeniería de Sistemas', 'Edificio de Ingeniería', 800000),
('Matemáticas', 'Edificio de Ciencias', 500000),
('Física', 'Edificio de Ciencias', 600000),
('Administración', 'Edificio de Negocios', 700000);

INSERT INTO profesor (nombre, email, departamento_id) VALUES
('Dr. Juan Pérez', 'juan.perez@uni.edu', 1),
('Dra. María García', 'maria.garcia@uni.edu', 2),
('Dr. Carlos Rodríguez', 'carlos.rodriguez@uni.edu', 3),
('Dra. Ana López', 'ana.lopez@uni.edu', 4);

INSERT INTO alumno (nombre, email, ciudad, departamento_id, gpa, fecha_nacimiento) VALUES
('Ana Gómez', 'ana.gomez@estudiante.edu', 'Medellín', 1, 4.2, '2000-03-15'),
('Luis Ríos', 'luis.rios@estudiante.edu', 'Bogotá', 1, 3.8, '1999-07-22'),
('Sara Díaz', 'sara.diaz@estudiante.edu', 'Cali', 2, 4.5, '2001-01-10'),
('Pedro Martín', 'pedro.martin@estudiante.edu', 'Medellín', 2, 3.9, '2000-11-05'),
('Laura Silva', 'laura.silva@estudiante.edu', 'Barranquilla', 3, 4.0, '1999-09-18'),
('Carlos Vega', 'carlos.vega@estudiante.edu', 'Bogotá', 1, 3.7, '2000-05-30'),
('Mónica Torres', 'monica.torres@estudiante.edu', 'Cali', 4, 4.1, '2001-02-14'),
('Diego Herrera', 'diego.herrera@estudiante.edu', 'Medellín', 3, 3.6, '2000-08-25');

INSERT INTO curso (codigo, nombre, creditos, departamento_id, profesor_id) VALUES
('BD001', 'Base de Datos I', 4, 1, 1),
('PROG001', 'Programación I', 4, 1, 1),
('MAT001', 'Cálculo I', 4, 2, 2),
('FIS001', 'Física I', 3, 3, 3),
('ADM001', 'Introducción a la Administración', 3, 4, 4),
('BD002', 'Base de Datos II', 4, 1, 1),
('PROG002', 'Programación II', 4, 1, 1);

INSERT INTO inscripcion (alumno_id, curso_id, calificacion, estado, fecha) VALUES
(1, 1, 4.5, 'completado', '2025-01-15'),
(1, 2, NULL, 'inscrito', '2025-01-20'),
(2, 1, 4.0, 'completado', '2025-01-15'),
(2, 3, NULL, 'inscrito', '2025-01-18'),
(3, 3, 4.8, 'completado', '2025-01-16'),
(3, 2, NULL, 'inscrito', '2025-01-22'),
(4, 3, 4.2, 'completado', '2025-01-17'),
(5, 4, 3.9, 'completado', '2025-01-19'),
(6, 1, NULL, 'inscrito', '2025-01-21'),
(7, 5, 4.3, 'completado', '2025-01-20'),
(8, 4, 3.8, 'completado', '2025-01-18');"""

SUBQUERIES_SQL = """-- subqueries.sql - Ejemplos de subconsultas
-- Base de Datos I - Semana 5

-- Subconsulta en WHERE
SELECT nombre, email, ciudad
FROM alumno
WHERE ciudad IN (
    SELECT DISTINCT ciudad 
    FROM alumno 
    WHERE alumno_id IN (
        SELECT alumno_id 
        FROM inscripcion 
        WHERE fecha >= '2025-01-15'
    )
);

-- Subconsulta en SELECT
SELECT 
    nombre,
    email,
    (SELECT COUNT(*) 
     FROM inscripcion i 
     WHERE i.alumno_id = a.alumno_id) AS cursos_inscritos
FROM alumno a
ORDER BY cursos_inscritos DESC;

-- Subconsulta en FROM (tabla derivada)
SELECT 
    ciudad,
    total_alumnos,
    ROUND(total_alumnos * 100.0 / (SELECT COUNT(*) FROM alumno), 2) AS porcentaje
FROM (
    SELECT ciudad, COUNT(*) AS total_alumnos
    FROM alumno
    GROUP BY ciudad
) AS estadisticas_ciudad
ORDER BY total_alumnos DESC;

-- EXISTS y NOT EXISTS
SELECT nombre, email
FROM alumno a
WHERE EXISTS (
    SELECT 1 
    FROM inscripcion i 
    WHERE i.alumno_id = a.alumno_id
);"""

SETS_SQL = """-- sets.sql - Operadores de conjuntos
-- Base de Datos I - Semana 5

-- UNION: Combina resultados sin duplicados
SELECT nombre, 'Alumno' AS tipo
FROM alumno
WHERE ciudad = 'Medellín'
UNION
SELECT nombre, 'Alumno' AS tipo
FROM alumno
WHERE ciudad = 'Bogotá'
ORDER BY nombre;

-- INTERSECT: Elementos comunes a ambas consultas
SELECT alumno_id
FROM inscripcion
WHERE curso_id = 1
INTERSECT
SELECT alumno_id
FROM inscripcion
WHERE curso_id = 2;

-- EXCEPT: Elementos de la primera consulta que no están en la segunda
SELECT alumno_id
FROM inscripcion
WHERE curso_id = 1
EXCEPT
SELECT alumno_id
FROM inscripcion
WHERE curso_id = 2;"""

FUNCTIONS_ACCESS_SQL = """-- functions_access.sql - Funciones y control de acceso
-- Base de Datos I - Semana 5

-- FUNCIONES DE TEXTO
SELECT 
    nombre,
    UPPER(nombre) AS nombre_mayuscula,
    LOWER(nombre) AS nombre_minuscula,
    LENGTH(nombre) AS longitud_nombre,
    CONCAT(nombre, ' (', ciudad, ')') AS nombre_ciudad
FROM alumno;

-- FUNCIONES DE FECHA
SELECT 
    nombre,
    fecha_nacimiento,
    AGE(fecha_nacimiento) AS edad_actual,
    EXTRACT(YEAR FROM fecha_nacimiento) AS año_nacimiento,
    NOW() AS fecha_actual
FROM alumno
WHERE fecha_nacimiento IS NOT NULL;

-- CONTROL DE ACCESO
CREATE USER usuario_demo WITH PASSWORD 'demo123';
GRANT SELECT ON TABLE alumno TO usuario_demo;
GRANT SELECT, INSERT, UPDATE ON TABLE curso TO usuario_demo;
REVOKE SELECT ON TABLE alumno FROM usuario_demo;"""

def aplicar_estilos():
    st.markdown("""
    <style>
    .main {
        background-color: #ffffff;
    }
    
    .header-principal {
        background: linear-gradient(135deg, #2c3e50 0%, #3498db 100%);
        color: white;
        padding: 2rem;
        border-radius: 8px;
        margin-bottom: 2rem;
        text-align: center;
    }
    
    .header-principal h1 {
        margin: 0;
        font-size: 2rem;
        font-weight: 600;
    }
    
    .schema-card {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 6px;
        border-left: 4px solid #3498db;
        margin: 1rem 0;
    }
    
    .ejercicio-box {
        background: white;
        border: 1px solid #dee2e6;
        border-radius: 6px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    
    .modo-docente-badge {
        background: #f39c12;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 4px;
        text-align: center;
        font-weight: 600;
    }
    
    .stCode {
        background-color: #f8f9fa !important;
        color: #2d3748 !important;
        border: 1px solid #dee2e6 !important;
        border-radius: 6px !important;
    }
    
    .stButton > button {
        background-color: #3498db;
        color: white;
        border: none;
        border-radius: 4px;
        padding: 0.5rem 1rem;
        transition: all 0.3s;
    }
    
    .stButton > button:hover {
        background-color: #2980b9;
        transform: translateY(-1px);
    }
    </style>
    """, unsafe_allow_html=True)

def validar_sintaxis_sql(codigo):
    """Validación básica de sintaxis SQL"""
    codigo = codigo.strip().upper()
    comandos_validos = ['SELECT', 'CREATE', 'INSERT', 'UPDATE', 'DELETE', 'ALTER', 'DROP', 'UNION', 'INTERSECT', 'EXCEPT', 'GRANT', 'REVOKE']
    
    if not codigo:
        return False, "El código está vacío"
    
    primer_comando = codigo.split()[0] if codigo.split() else ""
    if primer_comando in comandos_validos:
        if 'UNION' in codigo or 'INTERSECT' in codigo or 'EXCEPT' in codigo:
            return True, "Operador de conjuntos detectado"
        if 'GRANT' in codigo or 'REVOKE' in codigo:
            return True, "Comando de control de acceso detectado"
        return True, f"Sintaxis válida: {primer_comando}"
    
    return False, "Debe comenzar con un comando SQL válido"

def calcular_progreso_total():
    """Calcula el progreso general"""
    teoria = sum(st.session_state.progreso_teoria.values())
    ejercicios = sum(st.session_state.ejercicios_completados)
    practica = sum(st.session_state.practica_completada)
    
    total_items = 3 + 10 + 6  
    completados = teoria + ejercicios + practica
    
    return (completados / total_items * 100) if total_items > 0 else 0

def vista_inicio():
    st.markdown("""
    <div class="header-principal">
        <h1>Semana 5 – Subconsultas, Operadores de Conjuntos y Funciones Avanzadas</h1>
        <p>SQL Avanzado / Control de Acceso</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        ### Objetivos de Aprendizaje
        
        Esta semana profundizaremos en técnicas avanzadas de SQL para:
        - Dominar el uso de subconsultas en diferentes contextos
        - Aplicar operadores de conjuntos para combinar resultados
        - Utilizar funciones útiles de PostgreSQL para texto, fechas y números
        - Implementar control de acceso básico con GRANT y REVOKE
        """)
        
        st.markdown("""
        ### Logros Esperados
        
        Al completar esta semana serás capaz de:
        - Escribir subconsultas en WHERE, SELECT y FROM
        - Usar EXISTS y NOT EXISTS para verificar existencia
        - Aplicar UNION, INTERSECT y EXCEPT para combinar consultas
        - Utilizar funciones de texto (UPPER, LOWER, LENGTH, CONCAT)
        - Manejar funciones de fecha (NOW, AGE, EXTRACT)
        - Otorgar y revocar permisos básicos en PostgreSQL
        """)
    
    with col2:
        st.markdown("### Indicador de Progreso")
        
        st.session_state.progreso_teoria['revise_teoria'] = st.checkbox(
            "✓ Revisé la teoría",
            value=st.session_state.progreso_teoria['revise_teoria']
        )
        
        st.session_state.progreso_teoria['complete_ejercicios'] = st.checkbox(
            "✓ Completé ejercicios guiados",
            value=st.session_state.progreso_teoria['complete_ejercicios']
        )
        
        st.session_state.progreso_teoria['hice_practica'] = st.checkbox(
            "✓ Hice práctica autónoma",
            value=st.session_state.progreso_teoria['hice_practica']
        )
        
        progreso = calcular_progreso_total()
        st.progress(progreso / 100)
        st.caption(f"Progreso total: {progreso:.0f}%")
    
    if st.session_state.modo_docente:
        st.markdown("""
        <div class="modo-docente-badge">
        MODO DOCENTE ACTIVO - Las soluciones están visibles
        </div>
        """, unsafe_allow_html=True)

def vista_contexto():
    st.markdown("## Contexto y Esquema de Base de Datos")
    
    st.markdown("""
    ### Sistema Universitario Completo
    
    Trabajaremos con una base de datos universitaria que incluye departamentos, profesores, 
    alumnos, cursos e inscripciones. Este esquema nos permite practicar subconsultas, 
    operadores de conjuntos y funciones avanzadas con datos realistas.
    """)
    
    st.markdown("""
    ### Relaciones del Sistema
    
    - **departamento** → tiene muchos → **profesores**, **alumnos**, **cursos**
    - **profesores** → enseñan → **cursos**
    - **alumnos** → se inscriben en → **cursos** (a través de **inscripciones**)
    - **inscripciones** → vincula → **alumnos** y **cursos** con calificaciones y fechas
    """)
    
    st.markdown("### Esquema Completo de Base de Datos")
    
    with st.expander("Ver DDL del Esquema Completo"):
        st.code(SCHEMA_SQL, language='sql')
    
    tabs = st.tabs(["departamento", "profesor", "alumno", "curso", "inscripcion"])
    
    with tabs[0]:
        st.markdown("#### Tabla departamento")
        dept_df = pd.DataFrame({
            'Columna': ['departamento_id', 'nombre', 'edificio', 'presupuesto', 'created_at'],
            'Tipo': ['SERIAL PK', 'VARCHAR(100)', 'VARCHAR(50)', 'NUMERIC(12,2)', 'TIMESTAMP'],
            'Restricciones': ['PRIMARY KEY', 'NOT NULL, UNIQUE', 'NULL', 'DEFAULT 0', 'DEFAULT NOW()']
        })
        st.table(dept_df)
        
        st.markdown("**Datos de Ejemplo:**")
        sample_dept = pd.DataFrame({
            'departamento_id': [1, 2, 3, 4],
            'nombre': ['Ingeniería de Sistemas', 'Matemáticas', 'Física', 'Administración'],
            'edificio': ['Edificio de Ingeniería', 'Edificio de Ciencias', 'Edificio de Ciencias', 'Edificio de Negocios'],
            'presupuesto': [800000, 500000, 600000, 700000]
        })
        st.dataframe(sample_dept, use_container_width=True)
    
    with tabs[1]:
        st.markdown("#### Tabla profesor")
        prof_df = pd.DataFrame({
            'Columna': ['profesor_id', 'nombre', 'email', 'departamento_id', 'fecha_contratacion', 'salario'],
            'Tipo': ['SERIAL PK', 'VARCHAR(100)', 'VARCHAR(150)', 'INT FK', 'DATE', 'NUMERIC(10,2)'],
            'Restricciones': ['PRIMARY KEY', 'NOT NULL', 'UNIQUE, NOT NULL', 'REFERENCES departamento', 'DEFAULT TODAY', 'NULL']
        })
        st.table(prof_df)
    
    with tabs[2]:
        st.markdown("#### Tabla alumno")
        student_df = pd.DataFrame({
            'Columna': ['alumno_id', 'nombre', 'email', 'ciudad', 'departamento_id', 'gpa', 'estado_alumno'],
            'Tipo': ['SERIAL PK', 'VARCHAR(100)', 'VARCHAR(150)', 'VARCHAR(50)', 'INT FK', 'NUMERIC(3,2)', 'VARCHAR(20)'],
            'Restricciones': ['PRIMARY KEY', 'NOT NULL', 'UNIQUE', 'NULL', 'REFERENCES departamento', 'CHECK 0-5.00', 'DEFAULT activo']
        })
        st.table(student_df)
        
        st.markdown("**Datos de Ejemplo:**")
        sample_students = pd.DataFrame({
            'alumno_id': [1, 2, 3, 4, 5],
            'nombre': ['Ana Gómez', 'Luis Ríos', 'Sara Díaz', 'Pedro Martín', 'Laura Silva'],
            'email': ['ana.gomez@estudiante.edu', 'luis.rios@estudiante.edu', 'sara.diaz@estudiante.edu', 
                     'pedro.martin@estudiante.edu', 'laura.silva@estudiante.edu'],
            'ciudad': ['Medellín', 'Bogotá', 'Cali', 'Medellín', 'Barranquilla'],
            'gpa': [4.2, 3.8, 4.5, 3.9, 4.0]
        })
        st.dataframe(sample_students, use_container_width=True)
    
    with tabs[3]:
        st.markdown("#### Tabla curso")
        course_df = pd.DataFrame({
            'Columna': ['curso_id', 'codigo', 'nombre', 'creditos', 'departamento_id', 'profesor_id'],
            'Tipo': ['SERIAL PK', 'VARCHAR(20)', 'VARCHAR(200)', 'INT', 'INT FK', 'INT FK'],
            'Restricciones': ['PRIMARY KEY', 'UNIQUE', 'NOT NULL', 'CHECK 1-6', 'REFERENCES departamento', 'REFERENCES profesor']
        })
        st.table(course_df)
    
    with tabs[4]:
        st.markdown("#### Tabla inscripcion")
        enroll_df = pd.DataFrame({
            'Columna': ['inscripcion_id', 'alumno_id', 'curso_id', 'fecha', 'calificacion', 'estado'],
            'Tipo': ['SERIAL PK', 'INT FK', 'INT FK', 'DATE', 'NUMERIC(3,2)', 'VARCHAR(20)'],
            'Restricciones': ['PRIMARY KEY', 'NOT NULL, CASCADE', 'NOT NULL', 'DEFAULT TODAY', 'CHECK 0-5', 'DEFAULT inscrito']
        })
        st.table(enroll_df)
    
    st.markdown("### Descargar Archivos SQL")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.download_button(
            label="📥 Descargar schema.sql",
            data=SCHEMA_SQL,
            file_name="schema.sql",
            mime="text/plain"
        )
    
    with col2:
        st.download_button(
            label="📥 Descargar subqueries.sql",
            data=SUBQUERIES_SQL,
            file_name="subqueries.sql",
            mime="text/plain"
        )
    
    with col3:
        st.download_button(
            label="📥 Descargar sets.sql",
            data=SETS_SQL,
            file_name="sets.sql",
            mime="text/plain"
        )
    
    with col4:
        st.download_button(
            label="📥 Descargar functions.sql",
            data=FUNCTIONS_ACCESS_SQL,
            file_name="functions_access.sql",
            mime="text/plain"
        )

def vista_ejercicios():
    st.markdown("## Ejercicios Guiados (10 Ejercicios Paso a Paso)")
    
    ejercicios = [
        {
            'titulo': 'Ejercicio 1: Subconsulta en WHERE',
            'enunciado': 'Lista todos los alumnos cuya ciudad aparece en inscripciones realizadas después del 15 de enero de 2025.',
            'pista': 'Usa una subconsulta en WHERE con IN para filtrar ciudades que aparecen en inscripciones recientes.',
            'codigo_base': """-- Alumnos de ciudades con inscripciones recientes
SELECT nombre, email, ciudad
FROM alumno
WHERE ciudad IN (
    -- Completa la subconsulta aquí
);""",
            'solucion': """SELECT nombre, email, ciudad
FROM alumno
WHERE ciudad IN (
    SELECT DISTINCT a.ciudad 
    FROM alumno a
    INNER JOIN inscripcion i ON a.alumno_id = i.alumno_id
    WHERE i.fecha >= '2025-01-15'
);"""
        },
        {
            'titulo': 'Ejercicio 2: Subconsulta en SELECT',
            'enunciado': 'Muestra el nombre de cada alumno junto con la cantidad de cursos en los que está inscrito.',
            'pista': 'Usa una subconsulta en SELECT para contar las inscripciones de cada alumno.',
            'codigo_base': """-- Nombre y cantidad de cursos por alumno
SELECT 
    nombre,
    -- Agrega la subconsulta para contar cursos
FROM alumno a
ORDER BY -- Ordena por cantidad de cursos""",
            'solucion': """SELECT 
    nombre,
    (SELECT COUNT(*) 
     FROM inscripcion i 
     WHERE i.alumno_id = a.alumno_id) AS cursos_inscritos
FROM alumno a
ORDER BY cursos_inscritos DESC;"""
        },
        {
            'titulo': 'Ejercicio 3: Subconsulta en FROM (Tabla Derivada)',
            'enunciado': 'Crea una consulta que muestre estadísticas de ciudades con el porcentaje de alumnos que representa cada ciudad.',
            'pista': 'Usa una subconsulta en FROM para crear una tabla temporal con estadísticas agrupadas.',
            'codigo_base': """-- Estadísticas de ciudades con porcentajes
SELECT 
    ciudad,
    total_alumnos,
    -- Agrega cálculo de porcentaje
FROM (
    -- Subconsulta para agrupar por ciudad
) AS estadisticas_ciudad;""",
            'solucion': """SELECT 
    ciudad,
    total_alumnos,
    ROUND(total_alumnos * 100.0 / (SELECT COUNT(*) FROM alumno), 2) AS porcentaje
FROM (
    SELECT ciudad, COUNT(*) AS total_alumnos
    FROM alumno
    GROUP BY ciudad
) AS estadisticas_ciudad
ORDER BY total_alumnos DESC;"""
        },
        {
            'titulo': 'Ejercicio 4: EXISTS - Alumnos con inscripciones',
            'enunciado': 'Encuentra todos los alumnos que tienen al menos una inscripción usando EXISTS.',
            'pista': 'Usa EXISTS en la cláusula WHERE para verificar la existencia de inscripciones.',
            'codigo_base': """-- Alumnos que tienen inscripciones
SELECT nombre, email
FROM alumno a
WHERE EXISTS (
    -- Completa la subconsulta con EXISTS
);""",
            'solucion': """SELECT nombre, email
FROM alumno a
WHERE EXISTS (
    SELECT 1 
    FROM inscripcion i 
    WHERE i.alumno_id = a.alumno_id
);"""
        },
        {
            'titulo': 'Ejercicio 5: NOT EXISTS - Alumnos sin inscripciones',
            'enunciado': 'Encuentra todos los alumnos que NO tienen inscripciones usando NOT EXISTS.',
            'pista': 'Usa NOT EXISTS para encontrar alumnos que no aparecen en la tabla inscripcion.',
            'codigo_base': """-- Alumnos sin inscripciones
SELECT nombre, email, ciudad
FROM alumno a
WHERE NOT EXISTS (
    -- Completa la subconsulta
);""",
            'solucion': """SELECT nombre, email, ciudad
FROM alumno a
WHERE NOT EXISTS (
    SELECT 1 
    FROM inscripcion i 
    WHERE i.alumno_id = a.alumno_id
);"""
        },
        {
            'titulo': 'Ejercicio 6: UNION de ciudades',
            'enunciado': 'Combina en un solo resultado todos los alumnos de Medellín y Bogotá, mostrando nombre y ciudad.',
            'pista': 'Usa UNION para combinar dos consultas SELECT con la misma estructura de columnas.',
            'codigo_base': """-- Combinar alumnos de Medellín y Bogotá
SELECT nombre, ciudad
FROM alumno
WHERE ciudad = 'Medellín'
-- Agrega UNION y la segunda consulta""",
            'solucion': """SELECT nombre, ciudad
FROM alumno
WHERE ciudad = 'Medellín'
UNION
SELECT nombre, ciudad
FROM alumno
WHERE ciudad = 'Bogotá'
ORDER BY ciudad, nombre;"""
        },
        {
            'titulo': 'Ejercicio 7: INTERSECT de cursos',
            'enunciado': 'Encuentra los alumnos que están inscritos tanto en "Base de Datos I" como en "Programación I".',
            'pista': 'Usa INTERSECT para encontrar alumnos comunes en ambos cursos. Necesitarás JOIN con la tabla curso.',
            'codigo_base': """-- Alumnos inscritos en ambos cursos
SELECT a.nombre
FROM alumno a
INNER JOIN inscripcion i1 ON a.alumno_id = i1.alumno_id
INNER JOIN curso c1 ON i1.curso_id = c1.curso_id
WHERE c1.nombre = 'Base de Datos I'
-- Agrega INTERSECT y la segunda parte""",
            'solucion': """SELECT a.nombre
FROM alumno a
INNER JOIN inscripcion i1 ON a.alumno_id = i1.alumno_id
INNER JOIN curso c1 ON i1.curso_id = c1.curso_id
WHERE c1.nombre = 'Base de Datos I'
INTERSECT
SELECT a.nombre
FROM alumno a
INNER JOIN inscripcion i2 ON a.alumno_id = i2.alumno_id
INNER JOIN curso c2 ON i2.curso_id = c2.curso_id
WHERE c2.nombre = 'Programación I';"""
        },
        {
            'titulo': 'Ejercicio 8: EXCEPT - Diferencia de conjuntos',
            'enunciado': 'Encuentra alumnos inscritos en "Base de Datos I" que NO están inscritos en "Programación I".',
            'pista': 'Usa EXCEPT para encontrar la diferencia entre dos conjuntos de alumnos.',
            'codigo_base': """-- Alumnos en BD I pero no en Prog I
SELECT a.nombre
FROM alumno a
INNER JOIN inscripcion i ON a.alumno_id = i.alumno_id
INNER JOIN curso c ON i.curso_id = c.curso_id
WHERE c.nombre = 'Base de Datos I'
-- Agrega EXCEPT y la segunda parte""",
            'solucion': """SELECT a.nombre
FROM alumno a
INNER JOIN inscripcion i ON a.alumno_id = i.alumno_id
INNER JOIN curso c ON i.curso_id = c.curso_id
WHERE c.nombre = 'Base de Datos I'
EXCEPT
SELECT a.nombre
FROM alumno a
INNER JOIN inscripcion i ON a.alumno_id = i.alumno_id
INNER JOIN curso c ON i.curso_id = c.curso_id
WHERE c.nombre = 'Programación I';"""
        },
        {
            'titulo': 'Ejercicio 9: Funciones de texto y fecha',
            'enunciado': 'Muestra el nombre en mayúsculas, longitud del nombre, y edad de cada alumno.',
            'pista': 'Usa UPPER(), LENGTH() y AGE() para manipular texto y calcular fechas.',
            'codigo_base': """-- Funciones de texto y fecha
SELECT 
    nombre,
    -- Agrega función para mayúsculas
    -- Agrega función para longitud
    -- Agrega función para calcular edad
FROM alumno
WHERE fecha_nacimiento IS NOT NULL;""",
            'solucion': """SELECT 
    nombre,
    UPPER(nombre) AS nombre_mayuscula,
    LENGTH(nombre) AS longitud_nombre,
    AGE(fecha_nacimiento) AS edad,
    EXTRACT(YEAR FROM AGE(fecha_nacimiento)) AS años
FROM alumno
WHERE fecha_nacimiento IS NOT NULL
ORDER BY años DESC;"""
        },
        {
            'titulo': 'Ejercicio 10: Control de acceso completo',
            'enunciado': 'Crea un usuario "usuario_demo", dale permisos de lectura en alumno, y luego revoca esos permisos.',
            'pista': 'Usa CREATE USER, GRANT SELECT y REVOKE para gestionar permisos.',
            'codigo_base': """-- Gestión completa de permisos
-- 1. Crear usuario
-- 2. Otorgar permisos
-- 3. Verificar permisos
-- 4. Revocar permisos""",
            'solucion': """-- 1. Crear usuario
CREATE USER usuario_demo WITH PASSWORD 'demo123';

-- 2. Otorgar permisos de lectura
GRANT SELECT ON TABLE alumno TO usuario_demo;
GRANT SELECT ON TABLE curso TO usuario_demo;

-- 3. Verificar permisos otorgados
SELECT table_name, privilege_type, grantee
FROM information_schema.table_privileges 
WHERE grantee = 'usuario_demo';

-- 4. Revocar permisos
REVOKE SELECT ON TABLE alumno FROM usuario_demo;
REVOKE SELECT ON TABLE curso FROM usuario_demo;"""
        }
    ]
    
    for i, ejercicio in enumerate(ejercicios):
        with st.container():
            col1, col2 = st.columns([10, 1])
            
            with col1:
                st.markdown(f"### {ejercicio['titulo']}")
            
            with col2:
                st.session_state.ejercicios_completados[i] = st.checkbox(
                    "✓",
                    key=f"ej_{i}",
                    value=st.session_state.ejercicios_completados[i]
                )
            
            st.markdown(f"**Enunciado:** {ejercicio['enunciado']}")
            
            with st.expander("💡 Mostrar pista"):
                st.info(ejercicio['pista'])
            
            codigo = st.text_area(
                "Tu solución:",
                value=ejercicio['codigo_base'],
                height=120,
                key=f"codigo_{i}"
            )
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button(f"Validar sintaxis", key=f"val_{i}"):
                    valido, mensaje = validar_sintaxis_sql(codigo)
                    if valido:
                        st.success(mensaje)
                    else:
                        st.warning(mensaje)
            
            with col2:
                if st.button(f"Ver resultado simulado", key=f"res_{i}"):
                    if i == 0:
                        resultado = pd.DataFrame({
                            'nombre': ['Ana Gómez', 'Luis Ríos'],
                            'email': ['ana.gomez@estudiante.edu', 'luis.rios@estudiante.edu'],
                            'ciudad': ['Medellín', 'Bogotá']
                        })
                        st.dataframe(resultado, use_container_width=True)
                    elif i == 1:
                        resultado = pd.DataFrame({
                            'nombre': ['Ana Gómez', 'Sara Díaz', 'Luis Ríos'],
                            'cursos_inscritos': [2, 2, 2]
                        })
                        st.dataframe(resultado, use_container_width=True)
                    elif i == 2:
                        resultado = pd.DataFrame({
                            'ciudad': ['Medellín', 'Bogotá', 'Cali', 'Barranquilla'],
                            'total_alumnos': [3, 2, 2, 1],
                            'porcentaje': [37.50, 25.00, 25.00, 12.50]
                        })
                        st.dataframe(resultado, use_container_width=True)
            
            with col3:
                if st.session_state.modo_docente:
                    if st.button(f"Mostrar solución", key=f"sol_{i}"):
                        st.code(ejercicio['solucion'], language='sql')
                else:
                    st.info("Activa modo docente para ver solución")
            
            st.divider()
    
    completados = sum(st.session_state.ejercicios_completados)
    if completados == 10:
        st.success(f"¡Excelente! Completaste todos los ejercicios ({completados}/10)")
        if st.session_state.modo_docente:
            st.balloons()
    else:
        st.info(f"Progreso: {completados}/10 ejercicios completados")

def vista_practica():
    st.markdown("## Práctica Autónoma (Sandbox)")
    
    st.markdown("Selecciona un reto para cargar el código base en el editor:")
    
    retos = [
        {
            'titulo': 'Subconsulta correlacionada',
            'codigo': """-- Cursos con múltiples inscripciones
SELECT 
    c.nombre AS curso,
    c.creditos,
    (SELECT COUNT(*) 
     FROM inscripcion i 
     WHERE i.curso_id = c.curso_id) AS estudiantes_inscritos
FROM curso c
WHERE (SELECT COUNT(*) 
       FROM inscripcion i 
       WHERE i.curso_id = c.curso_id) > 1
ORDER BY estudiantes_inscritos DESC;"""
        },
        {
            'titulo': 'UNION ALL con categorías',
            'codigo': """-- Lista de todas las personas del sistema
SELECT nombre, 'Alumno' AS categoria, ciudad AS ubicacion
FROM alumno
UNION ALL
SELECT nombre, 'Profesor' AS categoria, 'Campus' AS ubicacion
FROM profesor
ORDER BY categoria, nombre;"""
        },
        {
            'titulo': 'Subconsulta con MAX',
            'codigo': """-- Estudiantes con el GPA más alto
SELECT nombre, gpa, ciudad
FROM alumno
WHERE gpa = (
    SELECT MAX(gpa)
    FROM alumno
)
ORDER BY nombre;"""
        },
        {
            'titulo': 'Funciones de texto avanzadas',
            'codigo': """-- Análisis completo de nombres
SELECT 
    nombre,
    UPPER(nombre) AS mayuscula,
    LOWER(nombre) AS minuscula,
    LENGTH(nombre) AS longitud,
    CONCAT(nombre, ' (', ciudad, ')') AS nombre_completo,
    SUBSTRING(nombre, 1, 3) AS iniciales
FROM alumno
ORDER BY longitud DESC;"""
        },
        {
            'titulo': 'Análisis temporal completo',
            'codigo': """-- Análisis temporal de inscripciones
SELECT 
    EXTRACT(YEAR FROM fecha) AS año,
    EXTRACT(MONTH FROM fecha) AS mes,
    COUNT(*) AS inscripciones,
    COUNT(DISTINCT alumno_id) AS alumnos_únicos
FROM inscripcion
GROUP BY EXTRACT(YEAR FROM fecha), EXTRACT(MONTH FROM fecha)
ORDER BY año DESC, mes DESC;"""
        },
        {
            'titulo': 'Control de acceso por roles',
            'codigo': """-- Gestión de roles y permisos
-- Crear rol de solo lectura
CREATE ROLE rol_lectura;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO rol_lectura;

-- Crear usuario y asignar rol
CREATE USER consultor WITH PASSWORD 'consultor123';
GRANT rol_lectura TO consultor;

-- Verificar permisos del rol
SELECT 
    r.rolname,
    p.table_name,
    p.privilege_type
FROM pg_roles r
JOIN information_schema.table_privileges p ON r.rolname = p.grantee
WHERE r.rolname = 'rol_lectura';"""
        }
    ]
    
    cols = st.columns(3)
    for i, reto in enumerate(retos):
        with cols[i % 3]:
            if st.button(reto['titulo'], key=f"reto_{i}"):
                st.session_state.codigo_sandbox = reto['codigo']
                st.rerun()
            
            st.session_state.practica_completada[i] = st.checkbox(
                "✓ Completado",
                key=f"prac_{i}",
                value=st.session_state.practica_completada[i]
            )
    
    st.markdown("### Editor SQL")
    codigo = st.text_area(
        "Escribe o modifica tu consulta SQL:",
        value=st.session_state.codigo_sandbox,
        height=300,
        key="sandbox"
    )
    st.session_state.codigo_sandbox = codigo
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Validar sintaxis"):
            valido, mensaje = validar_sintaxis_sql(codigo)
            if valido:
                st.success(mensaje)
            else:
                st.warning(mensaje)
    
    with col2:
        if st.button("Limpiar editor"):
            st.session_state.codigo_sandbox = "-- Escribe tu consulta SQL aquí\n"
            st.rerun()
    
    with col3:
        st.info(f"Retos completados: {sum(st.session_state.practica_completada)}/6")

def vista_referencia():
    st.markdown("## Referencia Rápida SQL Avanzado")
    
    st.markdown("### Tabla de Funciones y Comandos")
    
    comandos = pd.DataFrame({
        'Función/Comando': [
            'Subconsulta en WHERE', 'Subconsulta en SELECT', 'Subconsulta en FROM', 'EXISTS', 'NOT EXISTS',
            'UNION', 'UNION ALL', 'INTERSECT', 'EXCEPT',
            'UPPER(texto)', 'LOWER(texto)', 'LENGTH(texto)', 'CONCAT(a, b)', 'SUBSTRING(texto, inicio, longitud)',
            'NOW()', 'AGE(fecha)', 'EXTRACT(parte FROM fecha)', 'CURRENT_DATE', 'DATE_PART(parte, fecha)',
            'ROUND(numero, decimales)', 'ABS(numero)', 'CEIL(numero)', 'FLOOR(numero)', 'MOD(a, b)',
            'COUNT(*)', 'SUM(columna)', 'AVG(columna)', 'MAX(columna)', 'MIN(columna)',
            'GRANT privilegio', 'REVOKE privilegio', 'CREATE USER', 'CREATE ROLE'
        ],
        'Categoría': [
            'Subconsulta', 'Subconsulta', 'Subconsulta', 'Subconsulta', 'Subconsulta',
            'Conjuntos', 'Conjuntos', 'Conjuntos', 'Conjuntos',
            'Texto', 'Texto', 'Texto', 'Texto', 'Texto',
            'Fecha/Hora', 'Fecha/Hora', 'Fecha/Hora', 'Fecha/Hora', 'Fecha/Hora',
            'Matemática', 'Matemática', 'Matemática', 'Matemática', 'Matemática',
            'Agregación', 'Agregación', 'Agregación', 'Agregación', 'Agregación',
            'Permisos', 'Permisos', 'Permisos', 'Permisos'
        ],
        'Descripción': [
            'Filtra registros basándose en resultado de otra consulta',
            'Calcula un valor por cada fila del resultado principal',
            'Usa el resultado de una consulta como tabla temporal',
            'Verifica si existe al menos un registro que cumpla la condición',
            'Verifica que NO exista ningún registro que cumpla la condición',
            'Combina resultados de dos consultas eliminando duplicados',
            'Combina resultados de dos consultas manteniendo duplicados',
            'Retorna solo los elementos comunes a ambas consultas',
            'Retorna elementos de la primera consulta que no están en la segunda',
            'Convierte texto a mayúsculas',
            'Convierte texto a minúsculas',
            'Retorna la longitud de una cadena de texto',
            'Concatena (une) dos o más cadenas de texto',
            'Extrae una parte de una cadena de texto',
            'Retorna la fecha y hora actual',
            'Calcula la diferencia entre una fecha y la fecha actual',
            'Extrae una parte específica de una fecha (año, mes, día, etc.)',
            'Retorna la fecha actual (sin hora)',
            'Extrae una parte numérica de una fecha',
            'Redondea un número a cierta cantidad de decimales',
            'Retorna el valor absoluto de un número',
            'Redondea un número hacia arriba al entero más cercano',
            'Redondea un número hacia abajo al entero más cercano',
            'Retorna el resto de una división',
            'Cuenta el número total de filas',
            'Suma todos los valores de una columna',
            'Calcula el promedio de los valores de una columna',
            'Encuentra el valor máximo en una columna',
            'Encuentra el valor mínimo en una columna',
            'Otorga permisos específicos a un usuario o rol',
            'Revoca permisos previamente otorgados',
            'Crea un nuevo usuario de base de datos',
            'Crea un nuevo rol que puede agrupar permisos'
        ],
        'Ejemplo': [
            "WHERE ciudad IN (SELECT ciudad FROM tabla2)",
            "SELECT nombre, (SELECT COUNT(*) FROM inscripcion WHERE alumno_id = a.id)",
            "FROM (SELECT ciudad, COUNT(*) FROM alumno GROUP BY ciudad) AS stats",
            "WHERE EXISTS (SELECT 1 FROM inscripcion WHERE alumno_id = a.id)",
            "WHERE NOT EXISTS (SELECT 1 FROM inscripcion WHERE alumno_id = a.id)",
            "SELECT nombre FROM tabla1 UNION SELECT nombre FROM tabla2",
            "SELECT nombre FROM tabla1 UNION ALL SELECT nombre FROM tabla2",
            "SELECT id FROM tabla1 INTERSECT SELECT id FROM tabla2",
            "SELECT id FROM tabla1 EXCEPT SELECT id FROM tabla2",
            "UPPER('juan pérez') → 'JUAN PÉREZ'",
            "LOWER('MARÍA GARCÍA') → 'maría garcía'",
            "LENGTH('Hola mundo') → 10",
            "CONCAT('Juan', ' ', 'Pérez') → 'Juan Pérez'",
            "SUBSTRING('Hola mundo', 1, 4) → 'Hola'",
            "NOW() → '2025-01-20 14:30:00'",
            "AGE('1990-05-15') → '34 years 8 mons 5 days'",
            "EXTRACT(YEAR FROM '2025-01-20') → 2025",
            "CURRENT_DATE → '2025-01-20'",
            "DATE_PART('month', '2025-01-20') → 1",
            "ROUND(3.14159, 2) → 3.14",
            "ABS(-15.5) → 15.5",
            "CEIL(3.2) → 4",
            "FLOOR(3.8) → 3",
            "MOD(10, 3) → 1",
            "COUNT(*) → número total de filas",
            "SUM(salario) → suma de todos los salarios",
            "AVG(edad) → promedio de edades",
            "MAX(fecha_nacimiento) → fecha más reciente",
            "MIN(precio) → precio más bajo",
            "GRANT SELECT ON tabla TO usuario",
            "REVOKE SELECT ON tabla FROM usuario",
            "CREATE USER 'nuevo_usuario' WITH PASSWORD 'clave123'",
            "CREATE ROLE rol_lectura"
        ]
    })
    
    st.dataframe(comandos, use_container_width=True, height=600)
    
    st.markdown("### Ejemplos Rápidos")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Subconsulta compleja:**")
        st.code("""
SELECT nombre, ciudad
FROM alumno
WHERE ciudad IN (
    SELECT DISTINCT ciudad 
    FROM alumno 
    WHERE alumno_id IN (
        SELECT alumno_id 
        FROM inscripcion 
        WHERE fecha >= '2025-01-15'
    )
);""", language='sql')
        
        st.markdown("**Operadores de conjuntos:**")
        st.code("""
-- UNION
SELECT nombre FROM alumno WHERE ciudad = 'Medellín'
UNION
SELECT nombre FROM alumno WHERE ciudad = 'Bogotá';

-- INTERSECT
SELECT alumno_id FROM inscripcion WHERE curso_id = 1
INTERSECT
SELECT alumno_id FROM inscripcion WHERE curso_id = 2;""", language='sql')
    
    with col2:
        st.markdown("**Funciones útiles:**")
        st.code("""
-- Texto y fechas
SELECT 
    UPPER(nombre) AS nombre_mayus,
    LENGTH(nombre) AS longitud,
    CONCAT(nombre, ' (', ciudad, ')') AS completo,
    AGE(fecha_nacimiento) AS edad
FROM alumno;""", language='sql')
        
        st.markdown("**Control de acceso:**")
        st.code("""
-- Crear usuario y permisos
CREATE USER demo WITH PASSWORD 'demo123';
GRANT SELECT ON TABLE alumno TO demo;
REVOKE SELECT ON TABLE alumno FROM demo;""", language='sql')

# Sidebar
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 1rem;">
        <div style="background: #3498db;
                    width: 60px; height: 60px; border-radius: 8px;
                    margin: 0 auto; display: flex; align-items: center;
                    justify-content: center; color: white; font-size: 1.5rem;">
            🗄️
        </div>
        <h3 style="margin-top: 1rem;">Curso de Base de Datos</h3>
        <p style="color: #7f8c8d;">Semana 5 - SQL Avanzado</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.divider()
    
    st.markdown("### Navegación")
    pagina = st.selectbox(
        "Selecciona sección:",
        ["Inicio", "Contexto y Esquema", "Ejercicios Guiados", 
         "Práctica Autónoma", "Referencia Rápida"],
        label_visibility="collapsed"
    )
    
    st.divider()
    
    st.markdown("### Configuración")
    st.session_state.modo_docente = st.toggle(
        "Modo Docente",
        value=st.session_state.modo_docente,
        help="Activa para ver soluciones"
    )
    
    if st.session_state.modo_docente:
        st.success("Modo Docente Activo")
    
    st.divider()
    
    st.markdown("### Progreso General")
    progreso = calcular_progreso_total()
    st.progress(progreso / 100)
    st.caption(f"{progreso:.0f}% completado")
    
    with st.expander("Detalles"):
        teoria = sum(st.session_state.progreso_teoria.values())
        ejercicios = sum(st.session_state.ejercicios_completados)
        practica = sum(st.session_state.practica_completada)
        
        st.caption(f"Teoría: {teoria}/3")
        st.caption(f"Ejercicios: {ejercicios}/10")
        st.caption(f"Práctica: {practica}/6")
    
    if st.button("Reiniciar Progreso"):
        if st.checkbox("Confirmar reinicio"):
            for key in ['ejercicios_completados', 'practica_completada', 'progreso_teoria']:
                if key == 'progreso_teoria':
                    st.session_state[key] = {k: False for k in st.session_state[key]}
                else:
                    st.session_state[key] = [False] * len(st.session_state[key])
            st.session_state.codigo_sandbox = "-- Escribe tu consulta SQL aquí\n"
            st.success("Progreso reiniciado")
            st.rerun()

aplicar_estilos()

if pagina == "Inicio":
    vista_inicio()
elif pagina == "Contexto y Esquema":
    vista_contexto()
elif pagina == "Ejercicios Guiados":
    vista_ejercicios()
elif pagina == "Práctica Autónoma":
    vista_practica()
elif pagina == "Referencia Rápida":
    vista_referencia()

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #7f8c8d; padding: 2rem;">
    <p>SQL Avanzado - Curso de Base de Datos | Universidad Digital | 2025</p>
    <p style="font-size: 0.9rem;">Material educativo para consultas SQL complejas</p>
</div>
""", unsafe_allow_html=True)
