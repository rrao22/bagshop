from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import SupportTicket, User
from app.utils import send_ticket_email
from flask import jsonify

support = Blueprint('support', __name__)

# -------- SUPPORT HOME --------
@support.route('/support')
def support_home():
    return render_template('support/support_home.html')

# -------- RAISE TICKET --------
@support.route('/support/ticket', methods=['GET', 'POST'])
@login_required
def raise_ticket():
    if request.method == 'POST':
        subject  = request.form.get('subject')
        message  = request.form.get('message')
        category = request.form.get('category')

        ticket = SupportTicket(
            user_id  = current_user.id,
            subject  = subject,
            message  = message,
            category = category,
            status   = 'Open'
        )
        db.session.add(ticket)
        db.session.commit()

        # Send confirmation email
        send_ticket_email(ticket, current_user)

        flash('Ticket raised! We will reply within 24 hours 📧', 'success')
        return redirect(url_for('support.my_tickets'))

    return render_template('support/raise_ticket.html')

# -------- MY TICKETS --------
@support.route('/support/my-tickets')
@login_required
def my_tickets():
    tickets = SupportTicket.query.filter_by(
        user_id=current_user.id
    ).order_by(SupportTicket.created_at.desc()).all()
    return render_template('support/my_tickets.html', tickets=tickets)

# -------- VIEW TICKET --------
@support.route('/support/ticket/<int:ticket_id>')
@login_required
def view_ticket(ticket_id):
    ticket = SupportTicket.query.get_or_404(ticket_id)
    return render_template('support/view_ticket.html', ticket=ticket)

# -------- FAQ --------
@support.route('/faq')
def faq():
    return render_template('support/faq.html')
# -------- CHATBOT --------

@support.route('/chatbot', methods=['POST'])
def chatbot():
    from app.utils import get_chatbot_response
    data    = request.get_json()
    message = data.get('message', '')
    user    = current_user if current_user.is_authenticated else None
    reply   = get_chatbot_response(message, user)
    return jsonify({'reply': reply})