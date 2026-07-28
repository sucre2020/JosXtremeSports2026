from flask import Blueprint, render_template, request, flash, redirect, url_for, session

ticket_bp = Blueprint("ticket", __name__)

TICKET_TYPES = [
    {"name": "Regular", "price": 2000},
    {"name": "VIP", "price": 5000},
    {"name": "VVIP", "price": 10000},
]


@ticket_bp.route("/ticket", methods=["GET", "POST"])
def ticket():
    if request.method == "POST":
        ticket_type = request.form.get("ticket_type", "").strip()
        quantity = request.form.get("quantity", "1").strip()

        if not ticket_type:
            flash("Please select a ticket type.", "danger")
            return redirect(url_for("ticket.ticket"))

        try:
            quantity = int(quantity)
        except ValueError:
            flash("Quantity must be a valid number.", "danger")
            return redirect(url_for("ticket.ticket"))

        if quantity < 1:
            flash("Quantity must be at least 1.", "danger")
            return redirect(url_for("ticket.ticket"))

        selected_ticket = next(
            (ticket for ticket in TICKET_TYPES if ticket["name"].lower() == ticket_type.lower()),
            None
        )

        if not selected_ticket:
            flash("Invalid ticket selection.", "danger")
            return redirect(url_for("ticket.ticket"))

        total_amount = selected_ticket["price"] * quantity
        # flash(
        #     f"{quantity} {selected_ticket['name']} ticket(s) selected. Total amount: #{total_amount:,}",
        #     "success"
        # )
        session["ticket"] = {
            "firstName": request.form["firstName"],
            "lastName": request.form["lastName"],
            "email": request.form["email"],
            "ticket_type": ticket_type,
            "quantity": quantity,
            "amount": total_amount
        }
        # return redirect(url_for("ticket.ticket"))
        return redirect(url_for("ticketpayment.initialize_payment"))
        

    return render_template("ticket.html", ticket_types=TICKET_TYPES)