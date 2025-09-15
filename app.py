import streamlit as st
import pandas as pd
from datetime import datetime
import re

# Configuración de la página
st.set_page_config(
    page_title="Base de Datos I - Semana 5",
    page_icon="🗄️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inicialización del estado
def inicializar_estado():
    if 'ejercicios_completados' not in st.session_state:
        st.session_state.ejercicios_completados = [False] * 10
    
    if 'practica_completada' not in st.session_state:
        st.session_state.practica_completada = [False] * 6
    
    if 'modo_docente' not in st.session_state:
        st.session_state.modo_docente = False
    
    if 'progreso_teoria' not in st.session_state:
        st.session_state.progreso_teoria = {
            'revise_objetivos': False,
            'hice_ejercicios': False,
            'resolvi_practica': False
        }
    
    if 'codigo_sandbox' not in st.session_state:
        st.session_state.codigo_sandbox = "-- Escribe tu consulta SQL aquí\n"
    
    if 'faq' not in st.session_state:
        st.session_state.faq = []
    
    if 'soluciones_reveladas' not in st.session_state:
        st.session_state.soluciones_reveladas = [False] * 10

# Llamar inicialización
inicializar_estado()

# Contenido de archivos SQL
# Esquema de base de datos completo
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

SUBQUERIES_SQL = """-- subqueries.sql - Ejemplos de subconsultas en PostgreSQL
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

-- Subconsulta correlacionada
SELECT 
    c.nombre AS curso,
    c.creditos,
    (SELECT COUNT(*) 
     FROM inscripcion i 
     WHERE i.curso_id = c.curso_id) AS estudiantes_inscritos
FROM curso c
WHERE (SELECT COUNT(*) 
       FROM inscripcion i 
       WHERE i.curso_id = c.curso_id) > 1;

-- EXISTS y NOT EXISTS
SELECT nombre, email
FROM alumno a
WHERE EXISTS (
    SELECT 1 
    FROM inscripcion i 
    WHERE i.alumno_id = a.alumno_id
);

-- NOT EXISTS: alumnos sin inscripciones
SELECT nombre, email
FROM alumno a
WHERE NOT EXISTS (
    SELECT 1 
    FROM inscripcion i 
    WHERE i.alumno_id = a.alumno_id
);"""

SETS_SQL = """-- sets.sql - Operadores de conjuntos en PostgreSQL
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

-- UNION ALL: Combina resultados incluyendo duplicados
SELECT nombre, ciudad
FROM alumno
WHERE ciudad = 'Medellín'
UNION ALL
SELECT nombre, ciudad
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
WHERE curso_id = 2;

-- Operadores de conjuntos con múltiples columnas
SELECT nombre, ciudad
FROM alumno
WHERE ciudad = 'Medellín'
UNION
SELECT nombre, ciudad
FROM alumno
WHERE ciudad = 'Cali'
ORDER BY ciudad, nombre;

-- Combinando con ORDER BY (solo al final)
SELECT nombre, 'Estudiante' AS categoria
FROM alumno
UNION
SELECT nombre, 'Curso' AS categoria
FROM curso
ORDER BY categoria, nombre;"""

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
    EXTRACT(MONTH FROM fecha_nacimiento) AS mes_nacimiento,
    NOW() AS fecha_actual
FROM alumno
WHERE fecha_nacimiento IS NOT NULL;

-- FUNCIONES MATEMÁTICAS
SELECT 
    nombre,
    creditos,
    ROUND(creditos * 1.1, 1) AS creditos_aumentados,
    ABS(creditos - 3) AS diferencia_con_3,
    CEIL(creditos * 0.5) AS mitad_redondeada_arriba
FROM curso;

-- CONTROL DE ACCESO - GRANT
-- Crear usuario de ejemplo (solo para demostración)
-- CREATE USER usuario_demo WITH PASSWORD 'demo123';

-- Otorgar permisos de solo lectura sobre tabla alumno
-- GRANT SELECT ON TABLE alumno TO usuario_demo;

-- Otorgar permisos de lectura y escritura sobre curso
-- GRANT SELECT, INSERT, UPDATE ON TABLE curso TO usuario_demo;

-- Otorgar todos los permisos sobre inscripcion
-- GRANT ALL PRIVILEGES ON TABLE inscripcion TO usuario_demo;

-- CONTROL DE ACCESO - REVOKE
-- Revocar permisos específicos
-- REVOKE INSERT, UPDATE ON TABLE curso FROM usuario_demo;

-- Revocar todos los permisos
-- REVOKE ALL PRIVILEGES ON TABLE inscripcion FROM usuario_demo;

-- Ver permisos actuales
-- SELECT * FROM information_schema.table_privileges 
-- WHERE grantee = 'usuario_demo';

-- ROLES (concepto avanzado)
-- CREATE ROLE rol_lectura;
-- GRANT SELECT ON ALL TABLES IN SCHEMA public TO rol_lectura;
-- GRANT rol_lectura TO usuario_demo;"""

# Estilos CSS
def aplicar_estilos():
    st.markdown("""
    <style>
    .main {
        background-color: #ffffff;
    }
    
    /* Mejora de contraste para tabs */
    .stTabs [data-baseweb="tab-list"] {
        background-color: #f8f9fa;
        border-bottom: 2px solid #dee2e6;
        gap: 2px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: #ffffff;
        color: #2d3748;
        font-weight: 500;
        border: 1px solid #dee2e6;
        border-bottom: none;
        padding: 0.5rem 1rem;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background-color: #f1f5f9;
        color: #1a202c;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: #4a5568 !important;
        color: #ffffff !important;
        font-weight: 600;
        border-color: #4a5568 !important;
    }
    
    .header-principal {
        background: linear-gradient(135deg, #4a5568 0%, #718096 100%);
        color: white;
        padding: 2rem;
        border-radius: 8px;
        margin-bottom: 2rem;
    }
    
    .header-principal h1 {
        margin: 0;
        font-size: 2rem;
        font-weight: 500;
    }
    
    .concepto-card {
        background: white;
        padding: 1.5rem;
        border-radius: 6px;
        border-left: 3px solid #4a5568;
        margin: 1rem 0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    
    .concepto-card h4 {
        color: #1a202c;
        font-weight: 600;
    }
    
    .concepto-card p {
        color: #4a5568;
    }
    
    .ejercicio-container {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 6px;
        padding: 1.5rem;
        margin: 1.5rem 0;
    }
    
    .solucion-docente {
        background: #e8f4f8;
        border: 1px solid #2c5282;
        border-radius: 4px;
        padding: 1rem;
        margin-top: 1rem;
    }
    
    .modo-docente-activo {
        background: #fed7aa;
        color: #7c2d12;
        padding: 0.5rem 1rem;
        border-radius: 4px;
        font-weight: 600;
        text-align: center;
        margin: 1rem 0;
    }
    
    .progreso-card {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 6px;
        margin: 1rem 0;
        border: 1px solid #dee2e6;
    }
    
    .progreso-card h4 {
        color: #2d3748;
        margin-bottom: 1rem;
    }
    
    .resultado-tabla {
        background: white;
        padding: 1rem;
        border-radius: 4px;
        margin: 1rem 0;
        border: 1px solid #e5e7eb;
    }
    
    .tip-box {
        background: #fffbeb;
        border-left: 3px solid #d97706;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 4px;
        color: #78350f;
    }
    
    /* Botones con mejor contraste */
    .stButton > button {
        background: #4a5568;
        color: white;
        border: none;
        border-radius: 4px;
        padding: 0.5rem 1rem;
        font-weight: 500;
        transition: all 0.2s;
    }
    
    .stButton > button:hover {
        background: #2d3748;
        color: white;
    }
    
    /* Código con fondo claro para mejor legibilidad */
    .stCode, pre {
        background-color: #f7fafc !important;
        color: #1a202c !important;
        border: 1px solid #e2e8f0 !important;
        padding: 1rem !important;
        border-radius: 4px !important;
    }
    
    /* Asegurar buen contraste en todo el texto */
    p, li, span {
        color: #2d3748;
    }
    
    h1, h2, h3, h4, h5, h6 {
        color: #1a202c;
    }
    
    /* Radio buttons y checkboxes con mejor contraste */
    .stRadio > label {
        color: #2d3748 !important;
    }
    
    .stCheckbox > label {
        color: #2d3748 !important;
    }
    
    /* Expander con mejor contraste */
    .streamlit-expanderHeader {
        background-color: #f8f9fa;
        color: #1a202c !important;
        border: 1px solid #dee2e6;
    }
    
    /* Info, success, warning, error boxes */
    .stAlert {
        background-color: #f8f9fa;
        color: #1a202c;
        border: 1px solid #cbd5e0;
    }
    </style>
    """, unsafe_allow_html=True)

# Funciones auxiliares
def validar_sintaxis_sql(codigo):
    """Validación básica de sintaxis SQL"""
    codigo = codigo.strip().upper()
    comandos_validos = ['SELECT', 'CREATE', 'INSERT', 'UPDATE', 'DELETE', 'ALTER', 'DROP', 'UNION', 'INTERSECT', 'EXCEPT', 'GRANT', 'REVOKE']
    
    if not codigo:
        return False, "El código está vacío"
    
    primer_comando = codigo.split()[0] if codigo.split() else ""
    if primer_comando in comandos_validos:
        if 'JOIN' in codigo and 'ON' not in codigo:
            return False, "JOIN requiere cláusula ON"
        if 'GROUP BY' in codigo and 'SELECT' in codigo:
            return True, "Consulta con agregación detectada"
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
    
    total_items = len(st.session_state.progreso_teoria) + \
                  len(st.session_state.ejercicios_completados) + \
                  len(st.session_state.practica_completada)
    
    completados = teoria + ejercicios + practica
    
    return (completados / total_items * 100) if total_items > 0 else 0

# Vistas de la aplicación
def vista_inicio():
    st.markdown("""
    <div class="header-principal">
        <h1>Semana 5 – Subconsultas, Operadores de Conjuntos y Control de Acceso</h1>
        <p style="margin-top: 0.5rem; font-size: 1.1rem;">Base de Datos I | Universidad Digital</p>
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
        - Usar UNION, INTERSECT y EXCEPT para combinar consultas
        - Aplicar funciones de texto (UPPER, LOWER, LENGTH, CONCAT)
        - Manejar funciones de fecha (NOW, AGE, EXTRACT)
        - Utilizar funciones matemáticas básicas (ROUND, ABS)
        - Otorgar y revocar permisos básicos en PostgreSQL
        - Diseñar consultas complejas con múltiples técnicas
        """)
    
    with col2:
        st.markdown("""
        <div class="progreso-card">
        <h4>Tu Progreso</h4>
        </div>
        """, unsafe_allow_html=True)
        
        st.session_state.progreso_teoria['revise_objetivos'] = st.checkbox(
            "✓ Revisé objetivos",
            value=st.session_state.progreso_teoria['revise_objetivos']
        )
        
        st.session_state.progreso_teoria['hice_ejercicios'] = st.checkbox(
            "✓ Hice ejercicios guiados",
            value=st.session_state.progreso_teoria['hice_ejercicios']
        )
        
        st.session_state.progreso_teoria['resolvi_practica'] = st.checkbox(
            "✓ Resolví práctica autónoma",
            value=st.session_state.progreso_teoria['resolvi_practica']
        )
        
        progreso = calcular_progreso_total()
        st.progress(progreso / 100)
        st.caption(f"Progreso total: {progreso:.0f}%")
    
    if st.session_state.modo_docente:
        st.markdown("""
        <div class="modo-docente-activo">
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

def vista_conceptos():
    st.markdown("## Conceptos Clave")
    
    tabs = st.tabs(["Subconsultas", "Operadores de Conjuntos", "Funciones", "Control de Acceso"])
    
    with tabs[0]:
        st.markdown("""
        ### Subconsultas - Consultas Anidadas
        
        Las subconsultas son consultas SQL que se ejecutan dentro de otras consultas. 
        Pueden aparecer en diferentes cláusulas y proporcionan una forma poderosa de 
        combinar datos de múltiples fuentes.
        """)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            <div class="concepto-card">
            <h4>Subconsulta en WHERE</h4>
            <p>Filtra resultados basándose en el resultado de otra consulta.</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.code("""
-- Alumnos de ciudades con inscripciones recientes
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
        
        with col2:
            st.markdown("""
            <div class="concepto-card">
            <h4>Subconsulta en SELECT</h4>
            <p>Calcula valores adicionales para cada fila del resultado principal.</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.code("""
-- Contar cursos inscritos por alumno
SELECT 
    nombre,
    email,
    (SELECT COUNT(*) 
     FROM inscripcion i 
     WHERE i.alumno_id = a.alumno_id) AS cursos_inscritos
FROM alumno a
ORDER BY cursos_inscritos DESC;""", language='sql')
        
        st.markdown("**Subconsulta en FROM (Tabla Derivada):**")
        st.code("""
-- Estadísticas de ciudades con porcentajes
SELECT 
    ciudad,
    total_alumnos,
    ROUND(total_alumnos * 100.0 / (SELECT COUNT(*) FROM alumno), 2) AS porcentaje
FROM (
    SELECT ciudad, COUNT(*) AS total_alumnos
    FROM alumno
    GROUP BY ciudad
) AS estadisticas_ciudad
ORDER BY total_alumnos DESC;""", language='sql')
    
    with tabs[1]:
        st.markdown("""
        ### Operadores de Conjuntos
        
        Los operadores de conjuntos permiten combinar los resultados de dos o más 
        consultas SELECT en un solo resultado.
        """)
        
        operadores = {
            'Operador': ['UNION', 'UNION ALL', 'INTERSECT', 'EXCEPT'],
            'Descripción': [
                'Combina resultados eliminando duplicados',
                'Combina resultados incluyendo duplicados',
                'Elementos comunes a ambas consultas',
                'Elementos de la primera consulta que no están en la segunda'
            ],
            'Ejemplo': [
                'A ∪ B (sin duplicados)',
                'A ∪ B (con duplicados)',
                'A ∩ B',
                'A - B'
            ]
        }
        st.table(pd.DataFrame(operadores))
        
        st.code("""
-- UNION: Alumnos de Medellín o Bogotá (sin duplicados)
SELECT nombre, 'Medellín' AS ciudad
FROM alumno
WHERE ciudad = 'Medellín'
UNION
SELECT nombre, 'Bogotá' AS ciudad
FROM alumno
WHERE ciudad = 'Bogotá'
ORDER BY nombre;

-- INTERSECT: Alumnos inscritos en ambos cursos
SELECT alumno_id
FROM inscripcion
WHERE curso_id = 1
INTERSECT
SELECT alumno_id
FROM inscripcion
WHERE curso_id = 2;

-- EXCEPT: Alumnos del curso 1 que NO están en curso 2
SELECT alumno_id
FROM inscripcion
WHERE curso_id = 1
EXCEPT
SELECT alumno_id
FROM inscripcion
WHERE curso_id = 2;""", language='sql')
    
    with tabs[2]:
        st.markdown("""
        ### Funciones Útiles en PostgreSQL
        
        PostgreSQL ofrece una amplia gama de funciones para manipular datos.
        """)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Funciones de Texto:**")
            st.code("""
-- Manipulación de texto
SELECT 
    nombre,
    UPPER(nombre) AS mayuscula,
    LOWER(nombre) AS minuscula,
    LENGTH(nombre) AS longitud,
    CONCAT(nombre, ' (', ciudad, ')') AS completo
FROM alumno;""", language='sql')
            
            st.markdown("**Funciones de Fecha:**")
            st.code("""
-- Trabajo con fechas
SELECT 
    nombre,
    fecha_nacimiento,
    AGE(fecha_nacimiento) AS edad_actual,
    EXTRACT(YEAR FROM fecha_nacimiento) AS año,
    NOW() AS fecha_actual
FROM alumno;""", language='sql')
        
        with col2:
            st.markdown("**Funciones Matemáticas:**")
            st.code("""
-- Cálculos numéricos
SELECT 
    nombre,
    creditos,
    ROUND(creditos * 1.1, 1) AS aumentado,
    ABS(creditos - 3) AS diferencia,
    CEIL(creditos * 0.5) AS mitad_arriba
FROM curso;""", language='sql')
            
            st.markdown("**Funciones de Agregación:**")
            st.code("""
-- Estadísticas básicas
SELECT 
    ciudad,
    COUNT(*) AS total,
    AVG(LENGTH(nombre)) AS promedio_longitud,
    MAX(LENGTH(nombre)) AS max_longitud
FROM alumno
GROUP BY ciudad;""", language='sql')
    
    with tabs[3]:
        st.markdown("""
        ### Control de Acceso - GRANT y REVOKE
        
        PostgreSQL permite controlar quién puede acceder a qué datos mediante 
        permisos granulares.
        """)
        
        st.code("""
-- Crear usuario de ejemplo
CREATE USER usuario_demo WITH PASSWORD 'demo123';

-- Otorgar permisos de solo lectura
GRANT SELECT ON TABLE alumno TO usuario_demo;

-- Otorgar permisos de lectura y escritura
GRANT SELECT, INSERT, UPDATE ON TABLE curso TO usuario_demo;

-- Otorgar todos los permisos
GRANT ALL PRIVILEGES ON TABLE inscripcion TO usuario_demo;

-- Revocar permisos específicos
REVOKE INSERT, UPDATE ON TABLE curso FROM usuario_demo;

-- Revocar todos los permisos
REVOKE ALL PRIVILEGES ON TABLE inscripcion FROM usuario_demo;

-- Ver permisos actuales
SELECT * FROM information_schema.table_privileges 
WHERE grantee = 'usuario_demo';""", language='sql')
        
        st.info("""
        **Tipos de Permisos:**
        - **SELECT**: Leer datos
        - **INSERT**: Insertar nuevos registros
        - **UPDATE**: Modificar registros existentes
        - **DELETE**: Eliminar registros
        - **ALL PRIVILEGES**: Todos los permisos anteriores
        """)

def vista_ejercicios():
    st.markdown("## Ejercicios Guiados (Paso a Paso)")
    
    ejercicios = [
        {
            'titulo': 'Ejercicio 1: Subconsulta en WHERE',
            'enunciado': 'Lista todos los alumnos cuya ciudad aparece en inscripciones realizadas después del 15 de enero de 2025.',
            'pista': 'Usa una subconsulta en WHERE con IN para filtrar ciudades que aparecen en inscripciones recientes.',
            'plantilla': """-- Alumnos de ciudades con inscripciones recientes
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
            'plantilla': """-- Nombre y cantidad de cursos por alumno
SELECT 
    nombre,
    -- Agrega la subconsulta para contar cursos
FROM alumno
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
            'titulo': 'Ejercicio 3: UNION de ciudades',
            'enunciado': 'Combina en un solo resultado todos los alumnos de Medellín y Bogotá, mostrando nombre y ciudad.',
            'pista': 'Usa UNION para combinar dos consultas SELECT con la misma estructura de columnas.',
            'plantilla': """-- Combinar alumnos de Medellín y Bogotá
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
            'titulo': 'Ejercicio 4: INTERSECT de cursos',
            'enunciado': 'Encuentra los alumnos que están inscritos tanto en "Base de Datos I" como en "Programación I".',
            'pista': 'Usa INTERSECT para encontrar alumnos comunes en ambos cursos. Necesitarás JOIN con la tabla curso.',
            'plantilla': """-- Alumnos inscritos en ambos cursos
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
            'titulo': 'Ejercicio 5: Control de acceso',
            'enunciado': 'Crea un usuario ficticio llamado "usuario_demo" y dale permisos de solo lectura sobre la tabla "alumno".',
            'pista': 'Usa CREATE USER para crear el usuario y GRANT SELECT para dar permisos de lectura.',
            'plantilla': """-- Crear usuario y otorgar permisos
-- Crear usuario
-- Otorgar permisos de lectura""",
            'solucion': """-- Crear usuario
CREATE USER usuario_demo WITH PASSWORD 'demo123';

-- Otorgar permisos de solo lectura sobre tabla alumno
GRANT SELECT ON TABLE alumno TO usuario_demo;

-- Verificar permisos otorgados
SELECT * FROM information_schema.table_privileges 
WHERE grantee = 'usuario_demo';"""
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
            
            with st.expander("Ver pista"):
                st.info(ejercicio['pista'])
            
            codigo = st.text_area(
                "Tu solución:",
                value=ejercicio['plantilla'],
                height=120,
                key=f"codigo_{i}"
            )
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button(f"Validar", key=f"val_{i}"):
                    valido, mensaje = validar_sintaxis_sql(codigo)
                    if valido:
                        st.success(mensaje)
                    else:
                        st.error(mensaje)
            
            with col2:
                if st.button(f"Ver resultado simulado", key=f"res_{i}"):
                    if i == 0:
                        resultado = pd.DataFrame({
                            'nombre': ['Ana Gómez', 'Luis Ríos'],
                            'email': ['ana.gomez@uni.edu', 'luis.rios@uni.edu'],
                            'ciudad': ['Medellín', 'Bogotá']
                        })
                        st.dataframe(resultado, use_container_width=True)
                    elif i == 1:
                        resultado = pd.DataFrame({
                            'nombre': ['Ana Gómez', 'Luis Ríos', 'Sara Díaz'],
                            'cursos_inscritos': [2, 1, 1]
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
    total = len(ejercicios)
    
    if completados == total:
        st.success(f"¡Excelente! Completaste todos los ejercicios ({completados}/{total})")
    else:
        st.info(f"Progreso: {completados}/{total} ejercicios completados")

def vista_practica():
    st.markdown("## Práctica Autónoma (Sandbox)")
    
    st.markdown("Practica con estos retos avanzados. Haz clic para cargar el código base.")
    
    retos = [
        {
            'titulo': 'Subconsulta en FROM',
            'descripcion': 'Tabla derivada con estadísticas de ciudades',
            'codigo': """-- Estadísticas de ciudades con porcentajes
SELECT 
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
            'titulo': 'UNION ALL de cursos',
            'descripcion': 'Combinar listas de cursos con duplicados',
            'codigo': """-- UNION ALL: Cursos de diferentes departamentos
SELECT nombre, 'Sistemas' AS departamento
FROM curso
WHERE nombre LIKE '%Datos%'
UNION ALL
SELECT nombre, 'Programación' AS departamento
FROM curso
WHERE nombre LIKE '%Programación%'
ORDER BY departamento, nombre;"""
        },
        {
            'titulo': 'EXCEPT entre cursos',
            'descripcion': 'Cursos ofertados que no tienen inscripciones',
            'codigo': """-- Cursos sin inscripciones
SELECT c.nombre, c.creditos
FROM curso c
EXCEPT
SELECT c.nombre, c.creditos
FROM curso c
INNER JOIN inscripcion i ON c.curso_id = i.curso_id
ORDER BY c.nombre;"""
        },
        {
            'titulo': 'Función de fecha - Edad',
            'descripcion': 'Calcular edad de alumnos a partir de fecha de nacimiento',
            'codigo': """-- Calcular edad de alumnos
SELECT 
    nombre,
    fecha_nacimiento,
    EXTRACT(YEAR FROM AGE(fecha_nacimiento)) AS años,
    EXTRACT(MONTH FROM AGE(fecha_nacimiento)) AS meses_extra,
    AGE(fecha_nacimiento) AS edad_completa
FROM alumno
WHERE fecha_nacimiento IS NOT NULL
ORDER BY años DESC;"""
        },
        {
            'titulo': 'GRANT SELECT',
            'descripcion': 'Otorgar permisos de lectura a usuario demo',
            'codigo': """-- Crear usuario y otorgar permisos
CREATE USER usuario_demo WITH PASSWORD 'demo123';

-- Otorgar permisos de solo lectura
GRANT SELECT ON TABLE alumno TO usuario_demo;
GRANT SELECT ON TABLE curso TO usuario_demo;

-- Verificar permisos
SELECT 
    table_name,
    privilege_type,
    grantee
FROM information_schema.table_privileges 
WHERE grantee = 'usuario_demo'
ORDER BY table_name;"""
        }
    ]
    
    cols = st.columns(5)
    for i, reto in enumerate(retos):
        with cols[i]:
            if st.button(reto['titulo'], key=f"reto_{i}"):
                st.session_state.codigo_sandbox = reto['codigo']
                st.rerun()
            
            st.session_state.practica_completada[i] = st.checkbox(
                "✓ Hecho",
                key=f"prac_{i}",
                value=st.session_state.practica_completada[i]
            )
    
    codigo = st.text_area(
        "Editor SQL:",
        value=st.session_state.codigo_sandbox,
        height=250,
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
        if st.button("Limpiar"):
            st.session_state.codigo_sandbox = "-- Escribe tu consulta SQL aquí\n"
            st.rerun()
    
    with col3:
        if st.button("Copiar"):
            st.info("Selecciona el texto y copia con Ctrl+C")
    
    with st.expander("Ver descripción detallada de los retos"):
        for reto in retos:
            st.markdown(f"**{reto['titulo']}**")
            st.markdown(f"*{reto['descripcion']}*")
            st.code(reto['codigo'], language='sql')
    
    st.markdown("""
    <div class="tip-box">
    <strong>Tips de Buenas Prácticas:</strong>
    <ul>
    <li>Las subconsultas pueden ser costosas - úsalas cuando sea necesario</li>
    <li>UNION elimina duplicados, UNION ALL es más rápido si no necesitas eliminar duplicados</li>
    <li>Las funciones de fecha son muy útiles para análisis temporal</li>
    <li>Siempre otorga los permisos mínimos necesarios por seguridad</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

def vista_cheatsheet():
    st.markdown("## Cheat-sheet SQL Avanzado")
    
    comandos = pd.DataFrame({
        'Comando': [
            'Subconsulta en WHERE', 'Subconsulta en SELECT', 'Subconsulta en FROM',
            'UNION', 'UNION ALL', 'INTERSECT', 'EXCEPT',
            'UPPER()', 'LOWER()', 'LENGTH()', 'CONCAT()',
            'NOW()', 'AGE()', 'EXTRACT()',
            'ROUND()', 'ABS()', 'CEIL()',
            'GRANT', 'REVOKE'
        ],
        'Categoría': [
            'Subconsulta', 'Subconsulta', 'Subconsulta',
            'Conjuntos', 'Conjuntos', 'Conjuntos', 'Conjuntos',
            'Texto', 'Texto', 'Texto', 'Texto',
            'Fecha', 'Fecha', 'Fecha',
            'Número', 'Número', 'Número',
            'Permisos', 'Permisos'
        ],
        'Descripción': [
            'Filtra con resultado de otra consulta',
            'Calcula valores por fila',
            'Usa resultado como tabla temporal',
            'Combina sin duplicados',
            'Combina con duplicados',
            'Elementos comunes',
            'Elementos únicos de la primera',
            'Convierte a mayúsculas',
            'Convierte a minúsculas',
            'Longitud de cadena',
            'Concatena cadenas',
            'Fecha y hora actual',
            'Calcula diferencia de fechas',
            'Extrae parte de fecha',
            'Redondea número',
            'Valor absoluto',
            'Redondea hacia arriba',
            'Otorga permisos',
            'Revoca permisos'
        ]
    })
    
    st.dataframe(comandos, use_container_width=True)
    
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

def vista_faq():
    st.markdown("## FAQ - Dudas y Respuestas")
    
    st.markdown("### Enviar una Pregunta")
    
    with st.form("faq_form"):
        pregunta = st.text_area(
            "Tu pregunta:",
            placeholder="Escribe tu duda sobre subconsultas, operadores de conjuntos, funciones o control de acceso...",
            height=100
        )
        
        enviado = st.form_submit_button("Enviar Pregunta")
        
        if enviado and pregunta.strip():
            nueva_pregunta = {
                'id': len(st.session_state.faq) + 1,
                'pregunta': pregunta.strip(),
                'fecha': datetime.now().strftime("%Y-%m-%d %H:%M"),
                'estado': 'Pendiente',
                'respuesta': ''
            }
            st.session_state.faq.append(nueva_pregunta)
            st.success("Pregunta enviada correctamente")
            st.rerun()
    
    st.divider()
    
    st.markdown("### Preguntas Enviadas")
    
    if not st.session_state.faq:
        st.info("No hay preguntas enviadas aún.")
    else:
        for i, item in enumerate(st.session_state.faq):
            with st.expander(f"Pregunta #{item['id']} - {item['fecha']} - {item['estado']}"):
                st.markdown(f"**Pregunta:** {item['pregunta']}")
                
                if st.session_state.modo_docente:
                    st.markdown("**Respuesta del docente:**")
                    respuesta = st.text_area(
                        f"Respuesta para pregunta #{item['id']}:",
                        value=item['respuesta'],
                        key=f"respuesta_{i}",
                        height=100
                    )
                    
                    if st.button(f"Guardar respuesta", key=f"guardar_{i}"):
                        st.session_state.faq[i]['respuesta'] = respuesta
                        if respuesta.strip():
                            st.session_state.faq[i]['estado'] = 'Respondida'
                        else:
                            st.session_state.faq[i]['estado'] = 'Pendiente'
                        st.success("Respuesta guardada")
                        st.rerun()
                    
                    if st.button(f"Marcar como resuelta", key=f"resuelta_{i}"):
                        st.session_state.faq[i]['estado'] = 'Resuelta'
                        st.success("Pregunta marcada como resuelta")
                        st.rerun()
                else:
                    if item['respuesta']:
                        st.markdown(f"**Respuesta:** {item['respuesta']}")
                    else:
                        st.info("Pregunta pendiente de respuesta del docente.")

def vista_recursos():
    st.markdown("## Recursos Adicionales")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### Archivos SQL")
        
        st.download_button(
            label="Descargar subqueries.sql",
            data=SUBQUERIES_SQL,
            file_name="subqueries.sql",
            mime="text/plain"
        )
        
        st.download_button(
            label="Descargar sets.sql",
            data=SETS_SQL,
            file_name="sets.sql",
            mime="text/plain"
        )
        
        st.download_button(
            label="Descargar functions_access.sql",
            data=FUNCTIONS_ACCESS_SQL,
            file_name="functions_access.sql",
            mime="text/plain"
        )
    
    with col2:
        st.markdown("### Referencias Bibliográficas")
        
        st.markdown("""
        - **Marqués, M. (2009).** *Bases de datos.* 
          Castelló de la Plana: UJI.
          
        - **Pulido Romero, E. et al. (2019).** 
          *Base de datos.* México: Grupo Patria.
          
        - **PostgreSQL Documentation (2025).** 
          *Official PostgreSQL 17 Documentation.*
        """)
    
    with col3:
        st.markdown("### Enlaces Útiles")
        
        st.markdown("""
        - [PostgreSQL Subqueries](https://www.postgresql.org/docs/current/sql-expressions.html#SQL-SYNTAX-SUBQUERIES)
        - [Set Operations](https://www.postgresql.org/docs/current/queries-union.html)
        - [String Functions](https://www.postgresql.org/docs/current/functions-string.html)
        - [Date Functions](https://www.postgresql.org/docs/current/functions-datetime.html)
        - [Privileges](https://www.postgresql.org/docs/current/sql-grant.html)
        """)
    
    st.divider()
    
    st.info("""
    **Recomendación de estudio:** 
    Practica primero con subconsultas simples antes de combinarlas con operadores de conjuntos. 
    Las funciones de fecha son muy útiles para análisis temporal.
    El control de acceso es fundamental para la seguridad de la base de datos.
    """)

# Sidebar
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 1rem;">
        <div style="background: #4a5568;
                    width: 60px; height: 60px; border-radius: 8px;
                    margin: 0 auto; display: flex; align-items: center;
                    justify-content: center; color: white; font-size: 1.5rem;">
            🗄️
        </div>
        <h3 style="margin-top: 1rem;">Base de Datos I</h3>
        <p style="color: #718096;">Semana 5 - SQL Avanzado</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.divider()
    
    st.markdown("### Navegación")
    pagina = st.radio(
        "Selecciona sección:",
        ["Inicio", "Conceptos", "Ejercicios", "Práctica", "Cheat-sheet", "FAQ", "Recursos"],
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
        st.warning("**Modo Docente Activo**")
    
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
        st.caption(f"Ejercicios: {ejercicios}/5")
        st.caption(f"Práctica: {practica}/5")
    
    st.divider()
    
    if st.button("Reiniciar Progreso"):
        if st.checkbox("Confirmar"):
            for key in ['ejercicios_completados', 'practica_completada', 
                       'progreso_teoria', 'codigo_sandbox', 'faq']:
                if key in st.session_state:
                    if key == 'codigo_sandbox':
                        st.session_state[key] = "-- Escribe tu consulta SQL aquí\n"
                    elif key == 'faq':
                        st.session_state[key] = []
                    else:
                        st.session_state[key] = {k: False for k in st.session_state[key]} \
                                               if isinstance(st.session_state[key], dict) \
                                               else [False] * len(st.session_state[key])
            st.success("Progreso reiniciado")
            st.rerun()

# Aplicar estilos
aplicar_estilos()

# Render view based on navigation
if pagina == "Inicio":
    vista_inicio()
elif pagina == "Conceptos":
    vista_conceptos()
elif pagina == "Ejercicios":
    vista_ejercicios()
elif pagina == "Práctica":
    vista_practica()
elif pagina == "Cheat-sheet":
    vista_cheatsheet()
elif pagina == "FAQ":
    vista_faq()
elif pagina == "Recursos":
    vista_recursos()

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #718096; padding: 2rem;">
    <p>SQL Avanzado - Base de Datos I | Universidad Digital | 2025</p>
    <p style="font-size: 0.9rem;">Material educativo para consultas SQL complejas</p>
</div>
""", unsafe_allow_html=True)
