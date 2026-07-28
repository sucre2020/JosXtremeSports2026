from flask import (
    Blueprint,
    session,
    redirect,
    url_for,
    flash,
    request,
    render_template,
)
import os
import uuid
from datetime import datetime

import requests

PAYSTACK_SECRET_KEY = os.getenv("PAYSTACK_SECRET_KEY")

# Import MongoDB collection

from db.database import tickets_collection

ticketpayment_bp = Blueprint("ticketpayment", __name__)


# ---------------------------------
# Initialize Payment
# ---------------------------------
@ticketpayment_bp.route("/ticket/payment")
def initialize_payment():

    ticket = session.get("ticket")

    if not ticket:
        flash("No ticket selected.", "danger")
        return redirect(url_for("ticket.ticket"))

    headers = {
        "Authorization": f"Bearer {PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "email": ticket["email"],
        "amount": ticket["amount"] * 100,  # Paystack expects Kobo
        "callback_url": url_for(
            "ticketpayment.verify_payment",
            _external=True,
        ),
        "metadata": {
            "firstName": ticket["firstName"],
            "lastName": ticket["lastName"],
            "ticket_type": ticket["ticket_type"],
            "quantity": ticket["quantity"],
        },
    }

    response = requests.post(
        "https://api.paystack.co/transaction/initialize",
        json=payload,
        headers=headers,
    )

    result = response.json()
    # print("Status Code:", response.status_code)
    # print("Paystack Response:", result)

    if result.get("status"):
        return redirect(result["data"]["authorization_url"])

    flash("Unable to initialize payment.", "danger")
    return redirect(url_for("ticket.ticket"))


# ---------------------------------
# Verify Payment
# ---------------------------------
@ticketpayment_bp.route("/ticket/verify")
def verify_payment():

    reference = request.args.get("reference")

    if not reference:
        flash("Payment reference not found.", "danger")
        return redirect(url_for("ticket.ticket"))

    headers = {
        "Authorization": f"Bearer {PAYSTACK_SECRET_KEY}"
    }

    response = requests.get(
        f"https://api.paystack.co/transaction/verify/{reference}",
        headers=headers,
    )

    result = response.json()
    # print("Status Code:", response.status_code)
    # print("Paystack Response:", result)

    if (
        result.get("status")
        and result["data"]["status"] == "success"
    ):

        ticket = session.get("ticket")

        if not ticket:
            flash("Ticket session expired.", "danger")
            return redirect(url_for("ticket.ticket"))

        # Ticket type codes
        ticket_codes = {
            "Regular": "REG",
            "VIP": "VIP",
            "VVIP": "VVIP",
        }

        ticket_code = ticket_codes.get(
            ticket["ticket_type"],
            "GEN",
        )

        date_part = datetime.now().strftime("%d%m%y")
        random_part = uuid.uuid4().hex[:5].upper()

        ticket_number = (
            f"JXS26-{ticket_code}-{date_part}-{random_part}"
        )

        # Save to MongoDB
        ticket_data = {
            "ticket_number": ticket_number,
            "payment_reference": reference,
            "firstName": ticket["firstName"],
            "lastName": ticket["lastName"],
            "email": ticket["email"],
            "ticket_type": ticket["ticket_type"],
            "quantity": ticket["quantity"],
            "amount": ticket["amount"],
            "payment_status": "Paid",
            "payment_date": datetime.now(),
        }

        # Save ticket
        tickets_collection.insert_one(ticket_data)

        # Clear session
        session.pop("ticket", None)

        return render_template(
            "payment_success.html",
            ticket_number=ticket_number,
            payment=result["data"],
            ticket=ticket,
        )

    return render_template("payment_failed.html")