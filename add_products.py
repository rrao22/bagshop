from app import create_app, db
from app.models import Product

app = create_app()

with app.app_context():
    products = [
       #Product(name="Classic Tote Bag",      price=999,  category="tote",     stock=10, description="Spacious and stylish everyday tote bag.",        image="tote1.jpg"),
       #Product(name="Leather Handbag",        price=2499, category="handbag",  stock=8,  description="Premium leather handbag for all occasions.",      image="handbag1.jpg"),
       #Product(name="Travel Backpack",        price=1799, category="backpack", stock=15, description="Durable backpack perfect for travel and college.", image="backpack1.jpg"),
       #Product(name="Sling Bag",              price=799,  category="sling",    stock=20, description="Compact and trendy sling bag for daily use.",      image="sling1.jpg"),
       Product(name="Luxury Clutch",          price=1299, category="clutch",   stock=12, description="Elegant clutch for parties and events.",           image="clutch.jpg"),
       #Product(name="Canvas Shoulder Bag",    price=899,  category="tote",     stock=18, description="Casual canvas bag for everyday errands.",          image="tote2.jpg"),
       Product(name="Leather Handbag",        price=200 category="handbag",     stock=18, description="Casual canvas bag for everyday errands.",          image="handbag_1.jpeg"),
    ]

    db.session.add_all(products)
    db.session.commit()
    print("✅ 6 products added successfully!")