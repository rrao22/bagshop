from app import create_app, db
from app.models import Product

app = create_app()

with app.app_context():
    products = Product.query.all()
    print(f"Total products: {len(products)}")
    for p in products:
        print(f"  - {p.id}: {p.name} | {p.image}")