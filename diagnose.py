import os
from app import create_app
from app.models import Product

app = create_app()

with app.app_context():

    print("\n===== PRODUCTS IN DATABASE =====")
    products = Product.query.all()
    for p in products:
        print(f"ID:{p.id} | Name:{p.name} | Image:{p.image}")

    print("\n===== FILES IN STATIC/IMAGES =====")
    images_path = os.path.join('app', 'static', 'images')
    if os.path.exists(images_path):
        files = os.listdir(images_path)
        for f in files:
            print(f"  - {f}")
    else:
        print("❌ FOLDER DOES NOT EXIST!")

    print("\n===== CHECKING MATCH =====")
    for p in products:
        image_path = os.path.join('app', 'static', 'images', p.image)
        if os.path.exists(image_path):
            print(f"✅ {p.name} → {p.image} → FILE EXISTS")
        else:
            print(f"❌ {p.name} → {p.image} → FILE NOT FOUND!")