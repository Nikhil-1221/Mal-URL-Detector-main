from os import getenv
from datetime import datetime, timezone

from pymongo import MongoClient
from pymongo.errors import PyMongoError


MONGODB_URI = getenv("MONGODB_URI", "mongodb://localhost:27017")
DATABASE_NAME = getenv("DATABASE_NAME", "mal_url_detector")


import json
import os
import threading

DB_FILE = "local_db.json"
db_lock = threading.Lock()

class InMemoryCursor:
	def __init__(self, rows: list[dict]):
		self.rows = rows

	def sort(self, key: str, direction: int):
		reverse = direction == -1
		
		def safe_get(row):
			val = row.get(key)
			if isinstance(val, str):
				return val
			if val is None:
				return ""
			return str(val)

		self.rows.sort(key=safe_get, reverse=reverse)
		return self

	def __iter__(self):
		return iter(self.rows)


class InMemoryCollection:
	def __init__(self, collection_name: str, unique_key: str | None = None):
		self.collection_name = collection_name
		self.rows: list[dict] = []
		self.unique_key = unique_key
		self._load()

	def _load(self):
		with db_lock:
			if os.path.exists(DB_FILE):
				try:
					with open(DB_FILE, "r") as f:
						data = json.load(f)
						self.rows = data.get(self.collection_name, [])
				except Exception:
					self.rows = []

	def _save(self):
		with db_lock:
			data = {}
			if os.path.exists(DB_FILE):
				try:
					with open(DB_FILE, "r") as f:
						data = json.load(f)
				except Exception:
					pass
			data[self.collection_name] = self.rows
			with open(DB_FILE, "w") as f:
				json.dump(data, f, default=str)

	def create_index(self, *_args, **_kwargs):
		return None

	def find_one(self, query: dict):
		for row in self.rows:
			if all(row.get(key) == value for key, value in query.items()):
				return row
		return None

	def insert_one(self, doc: dict):
		if self.unique_key and any(row.get(self.unique_key) == doc.get(self.unique_key) for row in self.rows):
			raise ValueError(f"Duplicate key: {self.unique_key}")
		self.rows.append(doc)
		self._save()

	def find(self, query: dict, projection: dict | None = None):
		filtered: list[dict] = []
		for row in self.rows:
			if all(row.get(key) == value for key, value in query.items()):
				if projection:
					out = {}
					for key, value in row.items():
						if projection.get(key, 1) != 0:
							out[key] = value
					filtered.append(out)
				else:
					filtered.append(dict(row))
		return InMemoryCursor(filtered)

try:
	client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=2000)
	client.admin.command("ping")
	db = client[DATABASE_NAME]
	users_collection = db["users"]
	history_collection = db["history"]
	users_collection.create_index("email", unique=True)
	history_collection.create_index([("user_email", 1), ("created_at", -1)])
except PyMongoError:
	users_collection = InMemoryCollection("users", unique_key="email")
	history_collection = InMemoryCollection("history")
