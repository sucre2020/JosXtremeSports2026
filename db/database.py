from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()


db_username = os.getenv('DB_USERNAME')
db_password = os.getenv('DB_PASSWORD')

client = MongoClient(f"mongodb+srv://{db_username}:{db_password}@cluster0.yoczwia.mongodb.net/xtreme?retryWrites=true&w=majority&appName=Cluster0")
db = client['xtreme']

users_collection = db["users"]

tickets_collection = db["tickets"]

users_collection.create_index("username", unique=True)
users_collection.create_index("email", unique=True)
users_collection.create_index("phone_number", unique=True)

def test_connection():
    """
    Tests the MongoDB connection.
    """
    try:
        client.admin.command("ping")
        print("Successfully connected to MongoDB Atlas.")
    except Exception as e:
        print(f"❌ MongoDB Connection Failed: {e}")


# Run only when executed directly
if __name__ == "__main__":
    test_connection()