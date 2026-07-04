from app import create_app, db
from app.models import Product

app = create_app()

with app.app_context():
    # Update each product with correct filename
    # Change product ID and filename to match yours

    products_fix = {
        7: 'handbag_1.jpeg',    # ID 1 → correct filename
        # 2: 'tote_1.jpeg',     # add more products here
        # 3: 'backpack_1.jpeg',
    }

    for product_id, correct_image in products_fix.items():
        product = Product.query.get(product_id)
        if product:
            print(f"Fixing: {product.name}")
            print(f"  Was : {product.image}")
            product.image = correct_image
            print(f"  Now : {product.image}")

    db.session.commit()
    print("\n✅ All fixed!")