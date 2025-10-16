from flask import request, jsonify, session
from init import app
from validation import validate_signup, validate_login, create_task, update_validation
from database_operation import Create_operations
from datetime import datetime
import jwt

SECRET_KEY = "user_allow"

def login_id(token):
    decoded = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    return decoded.get("user_id")

@app.route('/signup', methods=['POST'])
@validate_signup
def signup():
    data = request.get_json()
    result = Create_operations.signup_method(data["name"], data["email"], data["password"])
    return jsonify(result), 200 if result["status"] == "success" else 400

@app.route('/login', methods=['POST'])
@validate_login
def login():
    data = request.get_json()
    result = Create_operations.login_method(data["email"], data["password"])
    return jsonify(result), 200 if result["status"] == "success" else 400

@app.route('/add_task', methods=['POST'])
@create_task
def add_task():
    data = request.get_json()
    token = session.get("token")
    if not token:
        return jsonify({"error": "Unauthorized"}), 401

    user_id = login_id(token)
    due_date = datetime.strptime(data["due_date"], "%Y-%m-%d")

    result = Create_operations.new_task(
        data["title"], data["description"], data["status"], data["priority"], due_date, user_id
    )
    return jsonify(result)

@app.route('/update_task/<task_id>', methods=['PUT'])
@update_validation
def update_task(task_id):
    data = request.get_json()
    token = session.get("token")
    user_id = login_id(token)
    due_date = datetime.strptime(data["due_date"], "%Y-%m-%d")
    result = Create_operations.update_task(task_id, data["title"], data["description"], data["status"], data["priority"], due_date, user_id)
    return jsonify(result)

@app.route('/delete_task/<task_id>', methods=['DELETE'])
def delete_task(task_id):
    token = session.get("token")
    user_id = login_id(token)
    result = Create_operations.delete_task(task_id, user_id)
    return jsonify(result)

@app.route('/filter/<field>', methods=['GET'])
def filter_task(field):
    token = session.get("token")
    user_id = login_id(token)
    result = Create_operations.filter_task(field, user_id)
    return jsonify(result)

@app.route('/sorted_data', methods=['GET'])
def sorted_data():
    token = session.get("token")
    user_id = login_id(token)
    result = Create_operations.sorted_data(user_id)
    return jsonify(result)

@app.route('/profile', methods=['GET'])
def profile():
    token = session.get("token")
    user_id = login_id(token)
    result = Create_operations.get_profile(user_id)
    return jsonify(result)

@app.route('/remove_session')
def remove_session():
    session.clear()
    return jsonify({"status": "success"})



@app.route('/update_user/', methods=['PUT'])
@validate_signup
def update_user():
    data = request.get_json()
    token = session.get("token")
    logged_in_user = login_id(token)


    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    result = Create_operations.update_user(logged_in_user, name, email, password)

    return jsonify(result),200 if result["status"] == "success" else 400



if __name__ == '__main__':
    app.secret_key = "testkey"
    app.run(debug=True)