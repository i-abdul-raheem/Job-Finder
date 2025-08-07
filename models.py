from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime, timedelta
import secrets
import string
from gridfs import GridFS

# MongoDB connection
client = MongoClient("MONGODB_CONNECTION_STRING")
db = client.job_scrapper
users_collection = db.users
password_reset_collection = db.password_resets
fs = GridFS(db)  # GridFS for file storage

class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.email = user_data['email']
        self.name = user_data['name']
        self.password_hash = user_data['password_hash']
        self.created_at = user_data['created_at']
        self._is_active = user_data.get('is_active', True)
        self.resume_filename = user_data.get('resume_filename')
        self.resume_uploaded_at = user_data.get('resume_uploaded_at')
        self.resume_file_id = user_data.get('resume_file_id')
    
    @property
    def is_active(self):
        return self._is_active
    
    @staticmethod
    def get_by_id(user_id):
        try:
            # Convert string ID back to ObjectId for MongoDB query
            object_id = ObjectId(user_id)
            user_data = users_collection.find_one({'_id': object_id})
            if user_data:
                return User(user_data)
        except Exception as e:
            print(f"Error loading user by ID {user_id}: {e}")
        return None
    
    @staticmethod
    def get_by_email(email):
        user_data = users_collection.find_one({'email': email.lower()})
        if user_data:
            return User(user_data)
        return None
    
    @staticmethod
    def create_user(email, name, password):
        # Check if user already exists
        if users_collection.find_one({'email': email.lower()}):
            return None, "Email already registered"
        
        # Create new user
        user_data = {
            'email': email.lower(),
            'name': name,
            'password_hash': generate_password_hash(password),
            'created_at': datetime.utcnow(),
            'is_active': True
        }
        
        result = users_collection.insert_one(user_data)
        user_data['_id'] = result.inserted_id
        return User(user_data), None
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    @staticmethod
    def create_password_reset_token(email):
        # Generate a random token
        token = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(32))
        
        # Store token with expiration (1 hour)
        reset_data = {
            'email': email.lower(),
            'token': token,
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=1)
        }
        
        # Remove any existing tokens for this email
        password_reset_collection.delete_many({'email': email.lower()})
        
        # Insert new token
        password_reset_collection.insert_one(reset_data)
        return token
    
    @staticmethod
    def verify_password_reset_token(token):
        reset_data = password_reset_collection.find_one({
            'token': token,
            'expires_at': {'$gt': datetime.utcnow()}
        })
        return reset_data
    
    @staticmethod
    def reset_password(token, new_password):
        reset_data = password_reset_collection.find_one({
            'token': token,
            'expires_at': {'$gt': datetime.utcnow()}
        })
        
        if not reset_data:
            return False, "Invalid or expired token"
        
        # Update user password
        result = users_collection.update_one(
            {'email': reset_data['email']},
            {'$set': {'password_hash': generate_password_hash(new_password)}}
        )
        
        if result.modified_count > 0:
            # Delete the used token
            password_reset_collection.delete_one({'token': token})
            return True, "Password reset successful"
        
        return False, "Failed to reset password"
    
    def upload_resume(self, file_data, filename):
        """Upload a resume for the user."""
        try:
            # Remove existing resume if any
            if self.resume_file_id:
                try:
                    fs.delete(ObjectId(self.resume_file_id))
                except:
                    pass  # File might not exist
            
            # Store file in GridFS
            file_id = fs.put(
                file_data,
                filename=filename,
                user_id=self.id,
                upload_date=datetime.utcnow()
            )
            
            # Update user record
            result = users_collection.update_one(
                {'_id': ObjectId(self.id)},
                {'$set': {
                    'resume_filename': filename,
                    'resume_uploaded_at': datetime.utcnow(),
                    'resume_file_id': str(file_id)
                }}
            )
            
            if result.modified_count > 0:
                self.resume_filename = filename
                self.resume_uploaded_at = datetime.utcnow()
                self.resume_file_id = str(file_id)
                return True, "Resume uploaded successfully"
            return False, "Failed to upload resume"
        except Exception as e:
            return False, f"Error uploading resume: {str(e)}"
    
    def remove_resume(self):
        """Remove the user's resume."""
        try:
            # Remove file from GridFS
            if self.resume_file_id:
                try:
                    fs.delete(ObjectId(self.resume_file_id))
                except:
                    pass  # File might not exist
            
            # Update user record
            result = users_collection.update_one(
                {'_id': ObjectId(self.id)},
                {'$unset': {
                    'resume_filename': "",
                    'resume_uploaded_at': "",
                    'resume_file_id': ""
                }}
            )
            
            if result.modified_count > 0:
                self.resume_filename = None
                self.resume_uploaded_at = None
                self.resume_file_id = None
                return True, "Resume removed successfully"
            return False, "Failed to remove resume"
        except Exception as e:
            return False, f"Error removing resume: {str(e)}"
    
    def get_resume_file(self):
        """Get the resume file from GridFS."""
        try:
            if not self.resume_file_id:
                return None
            return fs.get(ObjectId(self.resume_file_id))
        except Exception as e:
            print(f"Error getting resume file: {e}")
            return None
    
    def get_resume_info(self):
        """Get resume metadata."""
        if not self.resume_filename:
            return None
        return {
            'filename': self.resume_filename,
            'uploaded_at': self.resume_uploaded_at,
            'file_id': self.resume_file_id
        } 