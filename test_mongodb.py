from pymongo import MongoClient
import sys

try:
    # Connect to MongoDB
    client = MongoClient('mongodb://localhost:27017/')
    
    # The ismaster command is cheap and does not require auth.
    client.admin.command('ismaster')
    
    print("MongoDB connection successful!")
    
    # List all databases
    print("\nAvailable databases:")
    for db in client.list_database_names():
        print(f"- {db}")
        
except Exception as e:
    print(f"Error connecting to MongoDB: {str(e)}")
    sys.exit(1) 