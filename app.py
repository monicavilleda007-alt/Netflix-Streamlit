import streamlit as st
import pandas as pd
import firebase_admin
from firebase_admin import credentials, firestore
import psycopg2

# CONFIGURACION DE LA APLICACION
st.set_page_config(
    page_title="Netflix App",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 Netflix App")
st.write("Dashboard interactivo de películas")

# CONEXION A FIREBASE
@st.cache_resource
def conectar_firebase():

    if not firebase_admin._apps:

        firebase_config = dict(st.secrets["firebase"])

        firebase_config["private_key"] = (
            firebase_config["private_key"].replace("\\n", "\n")
        )

        cred = credentials.Certificate(firebase_config)

        firebase_admin.initialize_app(cred)

    return firestore.client()


db = conectar_firebase()

# OBTENER PELICULAS
@st.cache_data(ttl=60)
def obtener_peliculas():

    documentos = db.collection("movies").stream()

    peliculas = []

    for documento in documentos:
        peliculas.append(documento.to_dict())

    return pd.DataFrame(
        peliculas,
        columns=["name", "genre", "director", "company"]
    )

df = obtener_peliculas()

# MENU LATERAL
st.sidebar.title("🎬 Menú Netflix")

# MOSTRAR TODAS LAS PELICULAS
mostrar = st.sidebar.checkbox("Mostrar todos los filmes")

if mostrar:
    st.header("Todos los filmes")
    st.write(f"Total de películas: {len(df)}")
    st.dataframe(df, width="stretch")

# BUSCAR POR TITULO
st.sidebar.divider()
st.sidebar.subheader("🔎 Buscar películas")

titulo = st.sidebar.text_input("Título del filme:")

if st.sidebar.button("Buscar filmes"):

    if titulo.strip():

        resultados = df[
            df["name"].str.contains(
                titulo.strip(),
                case=False,
                na=False,
                regex=False
            )
        ]

        st.header("Resultados de búsqueda")
        st.write(f"Películas encontradas: {len(resultados)}")
        st.dataframe(resultados, width="stretch")

    else:
        st.warning("Escribe un título para buscar.")

# FILTRAR POR DIRECTOR
st.sidebar.divider()
st.sidebar.subheader("🎥 Buscar por director")

directores = sorted(
    df["director"].dropna().unique().tolist()
)

if directores:

    director = st.sidebar.selectbox(
        "Seleccionar director:",
        directores
    )

    if st.sidebar.button("Filtrar director"):

        resultados = df[df["director"] == director]

        st.header(f"Películas de {director}")
        st.write(f"Total de películas: {len(resultados)}")
        st.dataframe(resultados, width="stretch")

# AGREGAR NUEVA PELICULA
st.sidebar.divider()
st.sidebar.subheader("➕ Agregar nueva película")

with st.sidebar.form("nueva_pelicula"):

    nombre = st.text_input("Nombre de la película")
    genero = st.text_input("Género")
    director_nuevo = st.text_input("Director")
    compania = st.text_input("Compañía")

    guardar = st.form_submit_button("Guardar película")

if guardar:

    if all([
        nombre.strip(),
        genero.strip(),
        director_nuevo.strip(),
        compania.strip()
    ]):

        pelicula = {
            "name": nombre.strip(),
            "genre": genero.strip(),
            "director": director_nuevo.strip(),
            "company": compania.strip()
        }

        db.collection("movies").add(pelicula)

        obtener_peliculas.clear()

        st.sidebar.success("Película agregada correctamente")

        st.rerun()

    else:
        st.sidebar.warning("Completa todos los campos.")


# Conectar con PostgreSQL
def conectar_postgresql():

    conexion = psycopg2.connect(
        host=st.secrets["postgres"]["host"],
        port=st.secrets["postgres"]["port"],
        user=st.secrets["postgres"]["user"],
        password=st.secrets["postgres"]["password"],
        dbname=st.secrets["postgres"]["dbname"],
        sslmode=st.secrets["postgres"]["sslmode"]
    )

    return conexion


# FORMULARIO DE VISITANTES
st.sidebar.divider()
st.sidebar.header("📝 Libro de visitas")

with st.sidebar.form("formulario_visitas"):

    email = st.text_input("Correo electrónico")

    comentario = st.text_area("Escribe tu comentario")

    registrar = st.form_submit_button("Registrar visita")


if registrar:

    if email.strip() and comentario.strip() and "@" in email:

        try:
            with conectar_postgresql() as conexion:
                with conexion.cursor() as cursor:

                    cursor.execute(
                        """
                        INSERT INTO people (email, comment)
                        VALUES (%s, %s)
                        """,
                        (email.strip(), comentario.strip())
                    )

            st.sidebar.success(
                "¡Comentario registrado correctamente!"
            )

        except Exception as e:
            st.sidebar.error(
                f"Error: {type(e)._name_}"
            )

    else:
        st.sidebar.warning(
            "Ingresa un correo y comentario válidos."
        )


# CONSULTAR COMENTARIOS
st.sidebar.divider()

if st.sidebar.button("📖 Ver visitas"):

    try:
        with conectar_postgresql() as conexion:
            with conexion.cursor() as cursor:

                cursor.execute(
                    "SELECT email, comment FROM people"
                )

                visitas = cursor.fetchall()

        st.header("📖 Comentarios de visitantes")

        if visitas:

            df_visitas = pd.DataFrame(
                visitas,
                columns=["email", "comment"]
            )
            df_visitas["email"] = "Oculto por privacidad"

            st.write(f"Total de visitas: {len(df_visitas)}")

            st.dataframe(
                df_visitas,
                width="stretch"
            )

        else:
            st.info("Todavía no hay comentarios registrados.")

    except Exception:
        st.error(
            "No fue posible consultar los comentarios. "
            "Revisa la conexión a PostgreSQL."
        )
