# check.py
from app import create_app
from app.models import Product
import os

app = create_app()

with app.app_context():
    print("=== DATABASE ===")
    for p in Product.query.all():
        print(f"ID:{p.id} | {p.name} | image:{p.image}")

    print("\n=== FILES IN FOLDER ===")
    folder = os.path.join('app', 'static', 'images')
    for f in os.listdir(folder):
        print(f"  {f}")