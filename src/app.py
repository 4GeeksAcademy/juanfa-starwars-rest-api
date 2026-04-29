"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, Character, Planet, Favorite
from sqlalchemy import select
#from models import Person

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace("postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)

# Handle/serialize errors like a JSON object
@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

@app.route("/people")
def get_all_characters():
    statement = (
        select(Character)
    )
    characters = db.session.execute(statement).scalars().all()
    results = [char.serialize() for char in characters]
    return jsonify(results), 200

@app.route("/people/<int:person_id>")
def get_one_character(person_id: int):
    statement = (
        select(Character)
        .where(id=person_id)
    )
    character = db.session.execute(statement).scalar_one_or_one()
    if not character: #if character in None
        return jsonify(dict(message="character not found")), 404
    return jsonify(character.serialize()), 200

@app.route('/planets')
def get_all_planets():
    statement = (
        select(Planet)
    )
    planets = db.session.execute(statement).scalars().all()
    results = [planet.serialize() for planet in planets]
    return jsonify(results), 200

@app.route('/planets/<int:planet_id>')
def get_one_planet(planet_id: int):
    statement = (
        select(Planet)
        .where(id=planet_id)
    )
    planet = db.session.execute(statement).scalar_one_or_none()
    if not planet: #if character in None
        return jsonify(dict(message="planet not found")), 404
    return jsonify(planet.serialize()), 200

@app.route('/users/favorites', methods=["GET"])
def get_favorites():
    statement = select(Favorite).where(Favorite.user_id == 1)
    favorites = db.session.execute(statement).scalars().all()
    results = [fav.serialize() for fav in favorites]
    return jsonify(results), 200

@app.route('/favorite/planet/<int:planet_id>', methods=["POST"])
def add_favorite_planet(planet_id):
    user_id = 1

    new_favorite = Favorite(
        user_id = user_id,
        planet_id = planet_id
    )
    db.session.add(new_favorite)
    db.session.commit()
    return jsonify(dict(msg = "Added planet to favorites")), 201

@app.route('/favorite/planet/<int:planet_id>', methods=['DELETE'])
def delete_favorite_planet(planet_id):
    user_id = 1
    
    statement = select(Favorite).where(
        Favorite.user_id == user_id, 
        Favorite.planet_id == planet_id
    )
    favorite = db.session.execute(statement).scalar_one_or_none()

    if favorite is None:
        return jsonify({"msg": "Favorite not found"}), 404

    db.session.delete(favorite)
    db.session.commit()
    
    return jsonify({"msg": "Favorite removed"}), 200

# generate sitemap with all your endpoints
@app.route('/')
def sitemap():
    return generate_sitemap(app)

@app.route('/user', methods=['GET'])
def get_user():
    user_id = 1
    statement = select(User).where(User.id == user_id)

    user = db.session.execute(statement).scalar_one_or_none()
    
    if user is None:
        return jsonify({"msg": "User not found"}), 404

    return jsonify(user.serialize()), 200

# this only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)
