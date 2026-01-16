from flask import Flask, request
from flask_cors import CORS
from flask_restx import Api, Resource, fields
from db import get_db_connection

app = Flask(__name__)
CORS(app)

api = Api(
    app,
    title="DVD Collection API",
    version="1.0",
    description="Gestion complète de collection DVD / Blu-ray / Steelbook"
)

ns_movies = api.namespace("movies")
ns_persons = api.namespace("persons")
ns_formats = api.namespace("formats")
ns_editions = api.namespace("editions")
ns_collection = api.namespace("collection")

movie_model = api.model("Movie", {
    "id": fields.Integer(readOnly=True),
    "title": fields.String(required=True),
    "release_year": fields.Integer,
    "synopsis": fields.String
})

person_model = api.model("Person", {
    "id": fields.Integer(readOnly=True),
    "first_name": fields.String,
    "last_name": fields.String(required=True)
})

format_model = api.model("Format", {
    "id": fields.Integer(readOnly=True),
    "name": fields.String(required=True)
})

edition_model = api.model("Edition", {
    "id": fields.Integer(readOnly=True),
    "movie_id": fields.Integer(required=True),
    "ean": fields.String(required=True),
    "format_id": fields.Integer(required=True),
    "editor": fields.String,
    "is_steelbook": fields.Boolean
})

collection_model = api.model("CollectionItem", {
    "id": fields.Integer(readOnly=True),
    "edition_id": fields.Integer(required=True)
})

@api.route("/health")
class Health(Resource):
    def get(self):
        return {"status": "ok"}

# MOVIES
@ns_movies.route("/")
class Movies(Resource):
    @ns_movies.marshal_list_with(movie_model)
    def get(self):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM movie")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return data

    @ns_movies.expect(movie_model)
    def post(self):
        data = api.payload
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO movie (title, release_year, synopsis) VALUES (%s,%s,%s)",
            (data["title"], data.get("release_year"), data.get("synopsis"))
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"message": "Movie created"}, 201

@ns_movies.route("/<int:id>")
class Movie(Resource):
    def patch(self, id):
        data = api.payload
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE movie SET title=%s, release_year=%s, synopsis=%s WHERE id=%s",
            (data["title"], data.get("release_year"), data.get("synopsis"), id)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"message": "Movie updated"}

    def delete(self, id):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM movie WHERE id=%s", (id,))
        conn.commit()
        cursor.close()
        conn.close()
        return {"message": "Movie deleted"}

# PERSONS (acteurs / réalisateurs)
@ns_persons.route("/")
class Persons(Resource):
    @ns_persons.marshal_list_with(person_model)
    def get(self):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM person")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return data

    @ns_persons.expect(person_model)
    def post(self):
        data = api.payload
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO person (first_name, last_name) VALUES (%s,%s)",
            (data.get("first_name"), data["last_name"])
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"message": "Person created"}, 201

# FORMATS
@ns_formats.route("/")
class Formats(Resource):
    @ns_formats.marshal_list_with(format_model)
    def get(self):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM format")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return data

    @ns_formats.expect(format_model)
    def post(self):
        data = api.payload
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO format (name) VALUES (%s)", (data["name"],))
        conn.commit()
        cursor.close()
        conn.close()
        return {"message": "Format created"}, 201

# EDITIONS (références)
@ns_editions.route("/")
class Editions(Resource):
    @ns_editions.marshal_list_with(edition_model)
    def get(self):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM edition")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return data

    @ns_editions.expect(edition_model)
    def post(self):
        data = api.payload
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO edition
               (movie_id, ean, format_id, editor, is_steelbook)
               VALUES (%s,%s,%s,%s,%s)""",
            (
                data["movie_id"],
                data["ean"],
                data["format_id"],
                data.get("editor"),
                data.get("is_steelbook", False)
            )
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"message": "Edition created"}, 201

# COLLECTION
@ns_collection.route("/")
class Collection(Resource):
    @ns_collection.marshal_list_with(collection_model)
    def get(self):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM collection_item")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return data

    @ns_collection.expect(collection_model)
    def post(self):
        data = api.payload
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO collection_item (edition_id) VALUES (%s)",
            (data["edition_id"],)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"message": "Added to collection"}, 201

    def delete(self):
        id = request.args.get("id")
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM collection_item WHERE id=%s", (id,))
        conn.commit()
        cursor.close()
        conn.close()
        return {"message": "Removed from collection"}

if __name__ == "__main__":
    app.run(debug=True)
