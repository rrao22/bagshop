from flask_mail import Message
from flask import current_app
from app import mail
#from app.utils import send_order_email

def send_order_email(order, user):
    """Send order confirmation email to customer"""
    try:
        # Build items rows for email
        items_rows = ""
        for item in order.items:
            items_rows += f"""
            <tr>
                <td style="padding:10px;border-bottom:1px solid #eee;">
                    👜 {item.product.name}
                </td>
                <td style="padding:10px;border-bottom:1px solid #eee;text-align:center;">
                    {item.quantity}
                </td>
                <td style="padding:10px;border-bottom:1px solid #eee;text-align:right;">
                    ₹{item.price * item.quantity}
                </td>
            </tr>
            """

        # Build status badge color
        status_colors = {
            'Pending'  : '#ffc107',
            'Confirmed': '#198754',
            'Shipped'  : '#0dcaf0',
            'Delivered': '#198754',
            'Cancelled': '#dc3545',
        }
        status_color = status_colors.get(order.status, '#6c757d')

        # Payment method text
        payment_text = 'Cash on Delivery 🛵' if order.status == 'Confirmed' else 'Online Payment ✅'

        # Build full HTML email
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
          <meta charset="UTF-8">
        </head>
        <body style="margin:0;padding:0;background:#f4f4f4;font-family:Arial,sans-serif;">

          <div style="max-width:600px;margin:30px auto;background:white;border-radius:16px;overflow:hidden;box-shadow:0 4px 20px rgba(0,0,0,0.1);">

            <!-- Header -->
            <div style="background:#1a1a1a;padding:30px;text-align:center;">
              <h1 style="color:white;margin:0;font-size:28px;">👜 BagShop</h1>
              <p style="color:#aaa;margin:8px 0 0;">Your style, delivered!</p>
            </div>

            <!-- Order Confirmed Banner -->
            <div style="background:#d1e7dd;padding:20px;text-align:center;">
              <h2 style="color:#0f5132;margin:0;">🎉 Order Confirmed!</h2>
              <p style="color:#0f5132;margin:8px 0 0;">
                Hi {user.name}, your order has been placed successfully.
              </p>
            </div>

            <!-- Order Info -->
            <div style="padding:24px;">

              <!-- Order ID and Status -->
              <div style="display:flex;justify-content:space-between;align-items:center;
                          background:#f8f9fa;border-radius:10px;padding:16px;margin-bottom:20px;">
                <div>
                  <p style="margin:0;color:#666;font-size:13px;">Order ID</p>
                  <p style="margin:4px 0 0;font-size:18px;font-weight:bold;">#{order.id}</p>
                </div>
                <div style="text-align:right;">
                  <p style="margin:0;color:#666;font-size:13px;">Status</p>
                  <span style="background:{status_color};color:white;padding:4px 14px;
                               border-radius:20px;font-size:13px;font-weight:bold;
                               display:inline-block;margin-top:4px;">
                    {order.status}
                  </span>
                </div>
              </div>

              <!-- Order Status Timeline -->
              <div style="margin-bottom:24px;">
                <h3 style="font-size:16px;margin-bottom:20px;">📦 Delivery Progress</h3>

                <div style="display:flex;justify-content:space-between;
                            align-items:flex-start;position:relative;
                            padding:0 10px;">

                  <!-- Progress line behind circles -->
                  <div style="position:absolute;top:16px;left:15%;right:15%;
                              height:3px;background:#e9ecef;z-index:0;"></div>

                  <!-- Each Step -->
                  {''.join([
                    f"""
                    <div style="text-align:center;flex:1;position:relative;
                                z-index:1;padding:0 8px;">

                      <!-- Circle -->
                      <div style="width:34px;height:34px;border-radius:50%;
                                  margin:0 auto 10px auto;
                                  background:{"#1a1a1a" if step in get_completed_steps(order.status) else "#e9ecef"};
                                  color:{"white" if step in get_completed_steps(order.status) else "#999"};
                                  display:flex;align-items:center;
                                  justify-content:center;
                                  font-size:15px;font-weight:bold;
                                  border:3px solid {"#1a1a1a" if step in get_completed_steps(order.status) else "#e9ecef"};">
                        {"✓" if step in get_completed_steps(order.status) else "○"}
                      </div>

                      <!-- Label -->
                      <small style="color:{"#1a1a1a" if step in get_completed_steps(order.status) else "#999"};
                                    font-size:12px;font-weight:{"bold" if step == order.status else "normal"};
                                    display:block;line-height:1.4;">
                        {step}
                      </small>

                    </div>
                    """
                    for step in ['Pending', 'Confirmed', 'Shipped', 'Delivered']
                  ])}

                </div>
              </div>

              <!-- Items Table -->
              <h3 style="font-size:16px;margin-bottom:12px;">🛒 Items Ordered</h3>
              <table style="width:100%;border-collapse:collapse;margin-bottom:20px;">
                <thead>
                  <tr style="background:#f8f9fa;">
                    <th style="padding:10px;text-align:left;font-size:13px;color:#666;">Item</th>
                    <th style="padding:10px;text-align:center;font-size:13px;color:#666;">Qty</th>
                    <th style="padding:10px;text-align:right;font-size:13px;color:#666;">Price</th>
                  </tr>
                </thead>
                <tbody>
                  {items_rows}
                </tbody>
                <tfoot>
                  <tr>
                    <td colspan="2" style="padding:12px 10px;font-weight:bold;font-size:16px;">
                      Total
                    </td>
                    <td style="padding:12px 10px;font-weight:bold;font-size:16px;text-align:right;">
                      ₹{order.total}
                    </td>
                  </tr>
                </tfoot>
              </table>

              <!-- Payment and Address -->
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:20px;">

                <div style="background:#f8f9fa;border-radius:10px;padding:16px;">
                  <p style="margin:0 0 6px;color:#666;font-size:13px;">💳 Payment Method</p>
                  <p style="margin:0;font-weight:bold;">{payment_text}</p>
                </div>

                <div style="background:#f8f9fa;border-radius:10px;padding:16px;">
                  <p style="margin:0 0 6px;color:#666;font-size:13px;">📍 Delivery Address</p>
                  <p style="margin:0;font-size:13px;">{order.address}</p>
                </div>

              </div>

              <!-- Footer message -->
              <div style="background:#fff3cd;border-radius:10px;padding:16px;
                          text-align:center;margin-bottom:20px;">
                <p style="margin:0;color:#856404;font-size:13px;">
                  📱 We will send you updates when your order is shipped!
                  <br>Keep an eye on your email.
                </p>
              </div>

            </div>

            <!-- Footer -->
            <div style="background:#1a1a1a;padding:20px;text-align:center;">
              <p style="color:#aaa;margin:0;font-size:13px;">
                Thank you for shopping with BagShop! 🙏
              </p>
              <p style="color:#666;margin:8px 0 0;font-size:12px;">
                Questions? Reply to this email or visit our support page.
              </p>
            </div>

          </div>

        </body>
        </html>
        """

        # Plain text version (fallback)
        text_body = f"""
BagShop — Order Confirmed!

Hi {user.name}!

Your order #{order.id} has been confirmed.
Status: {order.status}
Total: Rs.{order.total}
Payment: {payment_text}
Address: {order.address}

Thank you for shopping with BagShop!
        """

        # Send the email
        msg = Message(
            subject    = f'✅ Order #{order.id} Confirmed — BagShop',
            recipients = [user.email],
            html       = html_body,
            body       = text_body
        )

        mail.send(msg)
        print(f"✅ Email sent to {user.email}")
        return True

    except Exception as e:
        print(f"❌ Email error: {str(e)}")
        return False


def get_completed_steps(status):
    """Returns which steps are completed based on current status"""
    all_steps = ['Pending', 'Confirmed', 'Shipped', 'Delivered']
    completed = []
    for step in all_steps:
        completed.append(step)
        if step == status:
            break
    return completed


def send_status_update_email(order, user):
    """Send email when order status changes"""
    try:
        status_messages = {
            'Confirmed': '✅ Your order has been confirmed!',
            'Shipped'  : '🚚 Your order is on the way!',
            'Delivered': '🎉 Your order has been delivered!',
            'Cancelled': '❌ Your order has been cancelled.',
        }

        status_colors = {
            'Confirmed': '#198754',
            'Shipped'  : '#0dcaf0',
            'Delivered': '#198754',
            'Cancelled': '#dc3545',
        }

        headline     = status_messages.get(order.status, 'Order Update')
        header_color = status_colors.get(order.status, '#1a1a1a')

        html_body = f"""
        <!DOCTYPE html>
        <html>
        <body style="font-family:Arial,sans-serif;background:#f4f4f4;padding:20px;">
          <div style="max-width:500px;margin:0 auto;background:white;
                      border-radius:16px;overflow:hidden;">

            <div style="background:{header_color};padding:24px;text-align:center;">
              <h2 style="color:white;margin:0;">{headline}</h2>
            </div>

            <div style="padding:24px;">
              <p>Hi <strong>{user.name}</strong>,</p>
              <p>Your Order <strong>#{order.id}</strong> status has been updated to:</p>

              <div style="text-align:center;margin:20px 0;">
                <span style="background:{header_color};color:white;padding:8px 24px;
                             border-radius:20px;font-size:18px;font-weight:bold;">
                  {order.status}
                </span>
              </div>

              <p style="color:#666;font-size:13px;">Total: ₹{order.total}</p>
              <p style="color:#666;font-size:13px;">Delivery to: {order.address}</p>
            </div>

            <div style="background:#1a1a1a;padding:16px;text-align:center;">
              <p style="color:#aaa;margin:0;font-size:13px;">👜 BagShop Team</p>
            </div>
          </div>
        </body>
        </html>
        """

        msg = Message(
            subject    = f'Order #{order.id} — {order.status} | BagShop',
            recipients = [user.email],
            html       = html_body
        )
        mail.send(msg)
        print(f"✅ Status email sent to {user.email}")
        return True

    except Exception as e:
        print(f"❌ Status email error: {str(e)}")
        return False
    
def get_chatbot_response(message, user=None):
    """Simple rule-based chatbot for BagShop"""
    message = message.lower().strip()

    # Order related
    if any(word in message for word in ['order', 'orders', 'my order']):
        if user:
            return f"You can track your orders here 👉 <a href='/orders'>My Orders</a>"
        return "Please <a href='/login'>login</a> to view your orders."

    # Delivery
    elif any(word in message for word in ['delivery', 'deliver', 'shipping', 'ship']):
        return "🚚 We deliver within 3-5 business days across India. Metro cities in 2-3 days!"

    # Return / refund
    elif any(word in message for word in ['return', 'refund', 'exchange']):
        return "↩️ We accept returns within 7 days of delivery. <a href='/support/ticket'>Raise a ticket</a> to start your return!"

    # Payment
    elif any(word in message for word in ['payment', 'pay', 'razorpay', 'upi', 'card']):
        return "💳 We accept Cash on Delivery, UPI, Credit/Debit Cards and Net Banking!"

    # Track order
    elif any(word in message for word in ['track', 'where', 'status']):
        return "📦 Track your order here 👉 <a href='/orders'>My Orders</a>"

    # Price / discount / offer
    elif any(word in message for word in ['price', 'discount', 'offer', 'sale', 'coupon']):
        return "🏷️ Check our latest collection for best prices! <a href='/products'>Shop Now</a>"

    # Bags / products
    elif any(word in message for word in ['bag', 'bags', 'handbag', 'tote', 'backpack']):
        return "👜 Browse our full collection here! <a href='/products'>View All Bags</a>"

    # Cancel
    elif any(word in message for word in ['cancel', 'cancellation']):
        return "❌ To cancel an order, please <a href='/support/ticket'>raise a ticket</a> immediately before it ships!"

    # Contact / human agent
    elif any(word in message for word in ['human', 'agent', 'person', 'talk', 'call', 'phone']):
        return "👩‍💼 Connect with our team! <a href='/support/ticket'>Raise a ticket</a> or <a href='https://wa.me/91XXXXXXXXXX' target='_blank'>WhatsApp us</a>!"

    # Greeting
    elif any(word in message for word in ['hi', 'hello', 'hey', 'hii', 'namaste']):
        return "👋 Hi there! Welcome to BagShop! How can I help you today?"

    # Thanks
    elif any(word in message for word in ['thank', 'thanks', 'ok', 'okay', 'good']):
        return "😊 You're welcome! Is there anything else I can help you with?"

    # FAQ
    elif any(word in message for word in ['faq', 'help', 'question']):
        return "❓ Check our <a href='/faq'>FAQ page</a> for quick answers!"

    # Default
    else:
        return "🤔 I'm not sure about that. <a href='/support/ticket'>Raise a ticket</a> and our team will help you within 24 hours!"
    
def send_ticket_email(ticket, user):
    """Send ticket confirmation email"""
    try:
        html_body = f"""
        <div style="font-family:Arial,sans-serif;max-width:500px;margin:0 auto;">
          <div style="background:#1a1a1a;padding:20px;text-align:center;border-radius:12px 12px 0 0;">
            <h2 style="color:white;margin:0;">👜 BagShop Support</h2>
          </div>
          <div style="padding:24px;border:1px solid #eee;border-radius:0 0 12px 12px;">
            <h3>🎫 Ticket #{ticket.id} Received!</h3>
            <p>Hi <strong>{user.name}</strong>,</p>
            <p>We've received your support request and will reply within <strong>24 hours</strong>.</p>
            <div style="background:#f8f9fa;border-radius:8px;padding:16px;margin:16px 0;">
              <p style="margin:0 0 8px;"><strong>Subject:</strong> {ticket.subject}</p>
              <p style="margin:0 0 8px;"><strong>Category:</strong> {ticket.category}</p>
              <p style="margin:0;"><strong>Message:</strong> {ticket.message}</p>
            </div>
            <p style="color:#666;font-size:13px;">
              Our team will reply to this email directly.<br>
              You can also track your ticket at
              <a href="/support/my-tickets">My Tickets</a>
            </p>
          </div>
        </div>
        """

        msg = Message(
            subject    = f'🎫 Ticket #{ticket.id} Received — BagShop Support',
            recipients = [user.email],
            html       = html_body
        )
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Ticket email error: {str(e)}")
        return False
