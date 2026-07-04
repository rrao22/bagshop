from app.utils import send_order_email, send_status_update_email
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app import db
from app.models import CartItem, Order, OrderItem
import razorpay

orders = Blueprint('orders', __name__)

# -------- CHECKOUT PAGE --------
@orders.route('/checkout')
@login_required
def checkout():
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()

    if not cart_items:
        flash('Your cart is empty!', 'warning')
        return redirect(url_for('cart.view_cart'))

    total = sum(item.product.price * item.quantity for item in cart_items)
    return render_template('orders/checkout.html', cart_items=cart_items, total=total)


# -------- PLACE ORDER --------
@orders.route('/create-order', methods=['POST'])
@login_required
def create_order():
    cart_items     = CartItem.query.filter_by(user_id=current_user.id).all()
    total          = sum(item.product.price * item.quantity for item in cart_items)
    address        = request.form.get('address')
    payment_method = request.form.get('payment_method')  # 'cod' or 'razorpay'

    if not address:
        flash('Please enter delivery address!', 'danger')
        return redirect(url_for('orders.checkout'))

    # -------- CASH ON DELIVERY --------
    if payment_method == 'cod':

        # Create order directly as confirmed
        new_order = Order(
            user_id = current_user.id,
            total   = total,
            status  = 'Confirmed',
            address = address
        )
        db.session.add(new_order)
        db.session.commit()

        # Save order items
        for item in cart_items:
            order_item = OrderItem(
                order_id   = new_order.id,
                product_id = item.product_id,
                quantity   = item.quantity,
                price      = item.product.price
            )
            db.session.add(order_item)

        db.session.commit()

        # Clear cart
        CartItem.query.filter_by(user_id=current_user.id).delete()
        db.session.commit()

        # Send confirmation email
        send_order_email(new_order, current_user)

        flash('Order placed successfully! Pay on delivery 🛵', 'success')
        return redirect(url_for('orders.order_detail', order_id=new_order.id))

    # -------- RAZORPAY --------
    elif payment_method == 'razorpay':
        try:
            client = razorpay.Client(
                auth=(
                    current_app.config['RAZORPAY_KEY_ID'],
                    current_app.config['RAZORPAY_KEY_SECRET']
                )
            )

            razorpay_order = client.order.create({
                'amount'         : int(total * 100),
                'currency'       : 'INR',
                'payment_capture': 1
            })

            new_order = Order(
                user_id = current_user.id,
                total   = total,
                status  = 'Pending',
                address = address
            )
            db.session.add(new_order)
            db.session.commit()

            for item in cart_items:
                order_item = OrderItem(
                    order_id   = new_order.id,
                    product_id = item.product_id,
                    quantity   = item.quantity,
                    price      = item.product.price
                )
                db.session.add(order_item)

            db.session.commit()

            return render_template('orders/payment.html',
                order          = new_order,
                razorpay_order = razorpay_order,
                key_id         = current_app.config['RAZORPAY_KEY_ID'],
                total          = total
            )

        except Exception as e:
            flash(f'Payment error: {str(e)}', 'danger')
            return redirect(url_for('orders.checkout'))


# -------- RAZORPAY PAYMENT SUCCESS --------
@orders.route('/payment-success', methods=['POST'])
@login_required
def payment_success():
    order_id            = request.form.get('order_id')
    razorpay_payment_id = request.form.get('razorpay_payment_id')

    order = Order.query.get(order_id)
    if order:
        order.status = 'Confirmed'
        db.session.commit()
        CartItem.query.filter_by(user_id=current_user.id).delete()
        db.session.commit()
        send_order_email(order, current_user) 

    flash('Payment successful! Order confirmed 🎉', 'success')
    return redirect(url_for('orders.order_detail', order_id=order_id))


# -------- MY ORDERS --------
@orders.route('/orders')
@login_required
def my_orders():
    all_orders = Order.query.filter_by(
        user_id=current_user.id
    ).order_by(Order.created_at.desc()).all()
    return render_template('orders/my_orders.html', orders=all_orders)


# -------- ORDER DETAIL --------
@orders.route('/orders/<int:order_id>')
@login_required
def order_detail(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template('orders/order_detail.html', order=order)