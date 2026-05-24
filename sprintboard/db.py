import os

from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

client = MongoClient(os.getenv("MONGO_URI"))

db = client[os.getenv("MONGO_DB")]

users_collection = db["users"]
sprints_collection = db["sprints"]
tasks_collection = db["tasks"]
activity_log_collection = db["activity_log"]