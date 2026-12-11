import firebase_admin
from firebase_admin import credentials, firestore

# Conectar con Firebase
cred = credentials.Certificate("firebase-key.json")
firebase_admin.initialize_app(cred)

db = firestore.client()

# Lista de las 19 peliculas restantes
peliculas = [
    ("Avatar", "Science Fiction", "James Cameron", "20th Century Fox"),
    ("Avatar: The Way of Water", "Science Fiction", "James Cameron", "20th Century Studios"),
    ("Jurassic Park", "Adventure", "Steven Spielberg", "Universal Pictures"),
    ("E.T.", "Science Fiction", "Steven Spielberg", "Universal Pictures"),
    ("Jaws", "Thriller", "Steven Spielberg", "Universal Pictures"),
    ("Indiana Jones and the Last Crusade", "Adventure", "Steven Spielberg", "Paramount Pictures"),
    ("Inception", "Science Fiction", "Christopher Nolan", "Warner Bros."),
    ("Interstellar", "Science Fiction", "Christopher Nolan", "Paramount Pictures"),
    ("The Dark Knight", "Action", "Christopher Nolan", "Warner Bros."),
    ("Dunkirk", "War", "Christopher Nolan", "Warner Bros."),
    ("Barbie", "Comedy", "Greta Gerwig", "Warner Bros."),
    ("Lady Bird", "Drama", "Greta Gerwig", "A24"),
    ("Little Women", "Drama", "Greta Gerwig", "Columbia Pictures"),
    ("Pulp Fiction", "Crime", "Quentin Tarantino", "Miramax"),
    ("Kill Bill: Volume 1", "Action", "Quentin Tarantino", "Miramax"),
    ("Django Unchained", "Western", "Quentin Tarantino", "Columbia Pictures"),
    ("The Grand Budapest Hotel", "Comedy", "Wes Anderson", "Fox Searchlight Pictures"),
    ("Moonrise Kingdom", "Comedy", "Wes Anderson", "Focus Features"),
    ("Fantastic Mr. Fox", "Animation", "Wes Anderson", "20th Century Fox")
]

# Consultar peliculas existentes para evitar duplicados
documentos = db.collection("movies").stream()

nombres_existentes = {
    documento.to_dict().get("name", "").casefold()
    for documento in documentos
}

agregadas = 0

# Insertar peliculas
for name, genre, director, company in peliculas:

    if name.casefold() not in nombres_existentes:

        db.collection("movies").add({
            "name": name,
            "genre": genre,
            "director": director,
            "company": company
        })

        agregadas += 1
        print(f"Agregada: {name}")

print(f"\nPeliculas nuevas agregadas: {agregadas}")
print("Proceso terminado correctamente.")