from flask import Blueprint, render_template, request
from flask_login import current_user
from app.models import Product, CartItem

shop = Blueprint('shop', __name__)

@shop.route('/')
def home():
    featured = Product.query.limit(3).all()
    return render_template('shop/home.html', featured=featured)

@shop.route('/products')
def products():
    category = request.args.get('category')
    if category:
        all_products = Product.query.filter_by(category=category).all()
    else:
        all_products = Product.query.all()
    return render_template('shop/products.html', products=all_products, category=category)

@shop.route('/product/<int:id>')
def product_detail(id):
    product = Product.query.get_or_404(id)
    return render_template('shop/product_detail.html', product=product)