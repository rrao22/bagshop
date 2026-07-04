from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required
from werkzeug.utils import secure_filename
from app import db
from app.models import Product, ProductImage, Order, User
import os

admin = Blueprint('admin', __name__)

ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp', 'gif'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_file(file):
    if file and file.filename != '' and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join(
            current_app.config['UPLOAD_FOLDER'], filename
        ))
        return filename
    return None

# -------- DASHBOARD --------
@admin.route('/admin')
@login_required
def dashboard():
    total_orders   = Order.query.count()
    total_products = Product.query.count()
    total_users    = User.query.count()
    recent_orders  = Order.query.order_by(
        Order.created_at.desc()
    ).limit(5).all()
    products = Product.query.all()
    return render_template('admin/dashboard.html',
        total_orders   = total_orders,
        total_products = total_products,
        total_users    = total_users,
        recent_orders  = recent_orders,
        products       = products
    )

# -------- ADD PRODUCT --------
@admin.route('/admin/add-product', methods=['GET', 'POST'])
@login_required
def add_product():
    if request.method == 'POST':
        name        = request.form.get('name')
        description = request.form.get('description')
        price       = float(request.form.get('price'))
        stock       = int(request.form.get('stock'))
        category    = request.form.get('category')

        # Save main cover photo
        main_image     = request.files.get('image')
        image_filename = save_file(main_image) or 'default.jpg'

        # Save 360 GIF
        gif_file     = request.files.get('gif')
        gif_filename = save_file(gif_file)

        # Create product in database
        product = Product(
            name        = name,
            description = description,
            price       = price,
            stock       = stock,
            category    = category,
            image       = image_filename,
            gif         = gif_filename
        )
        db.session.add(product)
        db.session.commit()

        # Save angle photos
        angles      = ['front', 'back', 'side', 'inside', 'detail']
        angle_files = request.files.getlist('angle_images')

        for i, file in enumerate(angle_files):
            filename = save_file(file)
            if filename:
                img = ProductImage(
                    product_id = product.id,
                    image      = filename,
                    angle      = angles[i] if i < len(angles) else f'view_{i+1}',
                    order      = i
                )
                db.session.add(img)

        db.session.commit()
        flash(f'✅ {name} added successfully!', 'success')
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/add_product.html')

# -------- EDIT PRODUCT --------
@admin.route('/admin/edit-product/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_product(id):
    product = Product.query.get_or_404(id)

    if request.method == 'POST':
        product.name        = request.form.get('name')
        product.description = request.form.get('description')
        product.price       = float(request.form.get('price'))
        product.stock       = int(request.form.get('stock'))
        product.category    = request.form.get('category')

        # Update cover photo if new one uploaded
        new_image = request.files.get('image')
        filename  = save_file(new_image)
        if filename:
            product.image = filename

        # Update GIF if new one uploaded
        new_gif  = request.files.get('gif')
        gif_name = save_file(new_gif)
        if gif_name:
            product.gif = gif_name

        # Add new angle photos
        angle_files = request.files.getlist('angle_images')
        for i, file in enumerate(angle_files):
            filename = save_file(file)
            if filename:
                img = ProductImage(
                    product_id = product.id,
                    image      = filename,
                    angle      = f'view_{len(product.images) + i + 1}',
                    order      = len(product.images) + i
                )
                db.session.add(img)

        db.session.commit()
        flash('✅ Product updated!', 'success')
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/edit_product.html', product=product)

# -------- DELETE PRODUCT --------
@admin.route('/admin/delete-product/<int:id>', methods=['POST'])
@login_required
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted!', 'info')
    return redirect(url_for('admin.dashboard'))

# -------- DELETE SINGLE IMAGE --------
@admin.route('/admin/delete-image/<int:image_id>', methods=['POST'])
@login_required
def delete_image(image_id):
    img        = ProductImage.query.get_or_404(image_id)
    product_id = img.product_id
    db.session.delete(img)
    db.session.commit()
    flash('Image deleted!', 'info')
    return redirect(url_for('admin.edit_product', id=product_id))

# -------- MANAGE ORDERS --------
@admin.route('/admin/orders')
@login_required
def manage_orders():
    all_orders = Order.query.order_by(
        Order.created_at.desc()
    ).all()
    return render_template('admin/orders.html', orders=all_orders)

# -------- UPDATE ORDER STATUS --------
@admin.route('/admin/update-status/<int:order_id>', methods=['POST'])
@login_required
def update_status(order_id):
    order        = Order.query.get_or_404(order_id)
    new_status   = request.form.get('status')
    order.status = new_status
    db.session.commit()
    flash(f'Order #{order_id} updated to {new_status}!', 'success')
    return redirect(url_for('admin.manage_orders'))

def save_file(file):
    if file and file.filename != '' and allowed_file(file.filename):
        filename = secure_filename(file.filename)

        # Make sure upload folder exists
        os.makedirs(
            current_app.config['UPLOAD_FOLDER'],
            exist_ok=True
        )

        # Save file
        save_path = os.path.join(
            current_app.config['UPLOAD_FOLDER'],
            filename
        )
        file.save(save_path)
        print(f"✅ Saved: {save_path}")  # debug
        return filename
    return None