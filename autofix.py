# autofix.py
import os
from app import create_app, db
from app.models import Product

app = create_app()

with app.app_context():

    folder = os.path.join('app', 'static', 'images')
    actual_files = os.listdir(folder)

    print("=== AUTO FIXING ALL PRODUCTS ===\n")

    for product in Product.query.all():
        db_image = product.image
        found    = False

        # Check 1 — exact match
        if db_image in actual_files:
            print(f"✅ OK      : {product.name} → {db_image}")
            found = True

        # Check 2 — same name different extension
        if not found:
            db_name = os.path.splitext(db_image)[0]  # name without extension
            for actual_file in actual_files:
                actual_name = os.path.splitext(actual_file)[0]
                if db_name.lower() == actual_name.lower():
                    print(f"🔧 FIXING  : {product.name}")
                    print(f"   Was     : {db_image}")
                    print(f"   Now     : {actual_file}")
                    product.image = actual_file
                    found = True
                    break

        # Check 3 — similar name (contains)
        if not found:
            db_name = os.path.splitext(db_image)[0].lower()
            for actual_file in actual_files:
                actual_name = os.path.splitext(actual_file)[0].lower()
                if db_name in actual_name or actual_name in db_name:
                    print(f"🔧 SIMILAR : {product.name}")
                    print(f"   Was     : {db_image}")
                    print(f"   Now     : {actual_file}")
                    product.image = actual_file
                    found = True
                    break

        # Still not found
        if not found:
            print(f"❌ MISSING : {product.name} → {db_image}")
            print(f"   Files available: {actual_files}")

    db.session.commit()
    print("\n✅ Done! Restart your app now.")