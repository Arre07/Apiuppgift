from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)
CORS(app)

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'webbserv' # Ändra namnet så det passar din databasserver
}

def get_db_connection():
    """Get a database connection"""
    try:
        connection = mysql.connector.connect(**db_config)
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def is_valid_user_data(data):
    return data and 'username' in data

@app.route('/', methods=['GET'])
def index():
    return '''<h1>API Documentation</h1>
    <ul>
        <li>GET /users - Returnerar en lista av alla användare</li>
        <li>GET /users/:id - Returnerar en användare angivet av det ID som angivits</li>
        <li>POST /users - Skapar en ny användare. Användaren ska se ut så här: { "username": "värde", "first_name": "värde", ... }</li>
    </ul>'''

@app.route('/add_user', methods=['POST'])
def add_user():

    try: 
        if is_valid_user_data(data): 

            data = request.get_json()  # Hämta data från requesten.
            username = data.get('username')
            first_name = data.get('first_name')
                
            connection = get_db_connection()
                
            cursor = connection.cursor()
            sql = "INSERT INTO users (username, name, password, email) VALUES (%s, %s)"
            cursor.execute(sql, (username, first_name))
                
            connection.commit() # commit() gör klart skrivningen till databasen
            user_id = cursor.lastrowid # cursor.lastrowid innehåller id på raden som skapades i DB
                
            user = {
            'id': user_id,
            'username': username,
            'first_name': first_name
            }
            return jsonify(user), 201 # HTTP Status 201 Created
        else:
            return jsonify({"ERROR" : "Missing username faile"}), 422
        
    except Exception as E: 
        print(f"error: {E}")
        return jsonify({"ERROR" : "Something wrong"})


@app.route('/users', methods=['GET'])
def get_users():
    """Get all users"""
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    sql = "SELECT * FROM users"
    cursor.execute(sql)
    users = cursor.fetchall()
   
    return jsonify(users)

@app.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Get all users"""
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    # hämta ENDAST user med id
    sql = "SELECT * FROM users WHERE id = %s"
    cursor.execute(sql, (user_id,))
    user = cursor.fetchone()
   
    return jsonify(user)   
    

def is_valid_user_data(data):
    return data and 'username' in data

@app.route('/users', methods=['POST'])
def create_user():
    data = request.get_json(silent=True)
   
    try:
        # skapa databaskoppling och gör databasgrejer
        if data and 'username' in data: # Verifierar att username skickats
            # Logik för databas här...
            #Gör INSERT i tabellen users i databasen
            username = data.get('username')
            name = data.get('name')
            email = data.get('email')
            password = data.get('password')
            hashed_password = generate_password_hash(password)
                
            connection = get_db_connection()
                
            cursor = connection.cursor()
            sql = "INSERT INTO users (username, name, email, password) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (username, name, email, hashed_password))
                
            connection.commit() # commit() gör klart skrivningen till databasen
            user_id = cursor.lastrowid # cursor.lastrowid innehåller id på raden som skapades i DB
                
            user = {
            'id': user_id,
            'username': username,
            'name': name,
            'email' : email,
            'password' : password}

            return jsonify(user), 201
        else:
            # Returnera ett JSON-objekt med felmeddelandet och statuskod 422
            return jsonify({"error": "Missing username field"}), 422

        # Returnera resultat
        # return jsonify({"id": new_id, "status": "User created"}), 201

    except Exception as err:
        print(f"Error: {err}")
        return jsonify({"error": "Something went wrong. Sorry!"}), 500
    

@app.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary = True)

    # 1. Hämta data från body (req.body)
    data = request.get_json(silent=True)
   
    #lägg till verifiering av data här vid behov, skicka t.ex. status 400
    try: 
        username = data.get('username')
        name = data.get('name')
        password = data.get('password')
        email = data.get('email')
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": "Invalid data format"}), 400
       
       
    # skapa databaskoppling (kod bortklippt) och använd UPDATE för att uppdatera databasen
    sql = """UPDATE users SET username = %s, name = %s, email = %s, password = %s WHERE id = %s"""
   
    # # 3. Kör frågan med en tupel av värden

    cursor.execute(sql, (username, name, email, password, user_id))
   
    connection.commit()

    # # Kontrollera om någon rad faktiskt uppdaterades
    if cursor.rowcount == 0:
        return jsonify({"error": "Användaren hittades inte"}), 404

    if not is_valid_user_data(data):
        return jsonify({"error": "Saknar viktig data"}), 422
    
    connection.close()

    return jsonify({"message": "Användare uppdaterad", "id": user_id}), 200


@app.route('/login', methods=['POST'])
def login():
    """User login"""
    data = request.get_json()
    user_name = data.get('username')
    password = data.get('password')
   
    connection = get_db_connection()
       
    cursor = connection.cursor(dictionary=True)
    sql = "SELECT * FROM users WHERE username = %s"
    cursor.execute(sql, (user_name,))
    user = cursor.fetchone()

    if not user or not check_password_hash(user['password'], password):
     return jsonify({'error': 'Invalid email or password'}), 401
   
    if 'password' in user: # ta bort password innan vi skickar tillbaka user info
        del user['password']

    return jsonify({
        'message': 'Login successful',
        'user': user
    })


if __name__ == '__main__':
   app.run(host='0.0.0.0', debug=True)