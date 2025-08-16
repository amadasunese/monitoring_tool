from database.base import get_session
from database.crud import create_user
from utils.security import get_password_hash
from database.models import User

def create_initial_admin():
    with get_session() as session:
        username = input('Enter user email')
        # Check if admin already exists
        existing_admin = session.query(User).filter_by(username=username).first()
        if existing_admin:
            print("Admin user already exists")
            return
        
        admin_password = input('Enter user password')
        hashed_password = get_password_hash(admin_password)

        user_name = input('Enter the name of the user')

        user_role = input('Enter the user role')
        
        create_user(
            username=username,
            email=username,
            hashed_password=hashed_password,
            full_name=user_name,
            role=user_role,
            is_active=True
        )
        print(f"User is created. Username: {username}, Password: {admin_password}")

if __name__ == "__main__":
    create_initial_admin()