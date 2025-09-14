from flask import Flask, request, jsonify, render_template, redirect, url_for

app = Flask(__name__)  # Initialize Flask app
users_db = {}  # In-memory user storage

@app.route('/')  # Define homepage route
def home():
    return "Hello, Flask!"

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if email in users_db:
        return jsonify({"error": "Email already exists!"}), 400

    users_db[email] = {
        "username": username,
        "email": email,
        "password": password  # Store the password securely (hashing recommended)
    }
    return jsonify({"message": "User registered successfully!"}), 201

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    user = users_db.get(email)
    if not user:
        return jsonify({"error": "User not found!"}), 404

    if user['password'] != password:  # Use hashed password comparison in production
        return jsonify({"error": "Invalid email or password!"}), 401

    # Here you can set a session or token for the logged-in user
    return jsonify({"message": "Login successful!"}), 200

if __name__ == '__main__':
    app.run(debug=True)  # Run the server
