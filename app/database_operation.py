from bson import ObjectId
from flask import session
from init import Database
import jwt
from pymongo import ASCENDING
from datetime import datetime, timedelta, timezone

SECRET_KEY = "user_allow"

class Create_operations:

    @staticmethod
    def signup_method(name, mail, password):
        db = Database.conn("users")
        if db.find_one({"email": mail}):
            return {"status": "error", "message": "Mail ID already exists"}

        db.insert_one({
            "name": name,
            "email": mail,
            "password": password,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        })
        return {"status": "success", "message": "User registered successfully"}

    @staticmethod
    def login_method(mail, password):
        db = Database.conn("users")
        user = db.find_one({"email": mail, "password": password})
        if not user:
            return {"status": "error", "message": "Invalid credentials"}

        token = jwt.encode(
            {
                "user_id": str(user["_id"]),
                "email": user["email"],
                "exp": datetime.utcnow() + timedelta(minutes=30)
            },
            SECRET_KEY,
            algorithm="HS256"
        )

        session.permanent = True
        session["token"] = token
        return {"status": "success", "message": "Login successful", "token": token}

    @staticmethod
    def new_task(title, description, status, priority, due_date, user_id):
        db = Database.conn("task_maintain")
        if not Database.conn("users").find_one({"_id": ObjectId(user_id)}):
            return {"status": "error", "message": "User not found"}

        db.insert_one({
            "title": title,
            "description": description,
            "status": status,
            "priority": priority,
            "due_date": due_date,
            "user_id": user_id,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        })
        return {"status": "success", "message": "Task created successfully"}

    @staticmethod
    def update_task(task_id, title, description, status, priority, due_date, user_id):
        db = Database.conn("task_maintain")
        task = db.find_one({"_id": ObjectId(task_id), "user_id": user_id})
        if not task:
            return {"status": "error", "message": "Task not found", "status_code": 404}

        update_data = {
            "title": title,
            "description": description,
            "status": status,
            "priority": priority,
            "due_date": due_date,
            "updated_at": datetime.now(timezone.utc)
        }

        result = db.update_one({"_id": ObjectId(task_id)}, {"$set": update_data})
        if result.modified_count == 0:
            return {"status": "error", "message": "No changes made", "status_code": 400}

        return {"status": "success", "message": "Task updated successfully"}

    @staticmethod
    def  delete_task(task_id, user_id):
        db = Database.conn("task_maintain")
        result = db.delete_one({"_id": ObjectId(task_id), "user_id": user_id})
        if result.deleted_count == 0:
            return {"status": "error", "message": "Task not found", "status_code": 404}
        return {"status": "success", "message": "Task deleted successfully"}

    @staticmethod
    def filter_task(field, user_id):
        db = Database.conn("task_maintain")
        query = {}
        if field in ["low", "medium", "high"]:
            query = {"priority": field, "user_id": user_id}
        elif field in ["pending", "complete"]:
            query = {"status": field, "user_id": user_id}
        else:
            return {"status": "error", "message": "Invalid filter field"}

        result = list(db.find(query))
        for item in result:
            item["_id"] = str(item["_id"])
        return result

    @staticmethod
    def sorted_data(user_id):
        db = Database.conn("task_maintain")
        tasks = list(db.find({"user_id": user_id}).sort("due_date", ASCENDING))
        for task in tasks:
            task["_id"] = str(task["_id"])
        return tasks

    @staticmethod
    def get_profile(user_id):
        db = Database.conn("users")
        user = db.find_one({"_id": ObjectId(user_id)})
        if not user:
            return {"status": "error", "message": "User not found"}
        return {
            "status": "success",
            "data": {
                "id": str(user["_id"]),
                "name": user["name"],
                "email": user["email"]
            }
        }


    @staticmethod
    def update_user(user_id, name, email, password=None):
            db = Database.conn("users")
            update_data = {
                "name": name,
                "email": email,
                "updated_at": datetime.now(timezone.utc)
            }

            
            if password:
                update_data["password"] = password

            result = db.update_one({"_id": ObjectId(user_id)}, {"$set": update_data})
            if result.modified_count == 0:
                return {"status": "error", "message": "No changes made", "status_code": 400}

            return {"status": "success", "message": "User updated successfully"}