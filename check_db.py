from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():
    users = User.query.all()
    print("\n===== REGISTERED USERS =====")
    for user in users:
        print(f"ID: {user.id} | Name: {user.name} | Email: {user.email} | Password: {user.password[:20]}...")
    print(f"\nTotal users: {len(users)}")