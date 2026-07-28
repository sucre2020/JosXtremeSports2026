from flask import Flask, render_template
from routes.index import index_bp
from routes.contact import contact_bp
from routes.register import register_bp
from routes.login import login_bp
from routes.logout import logout_bp
from routes.ticket import ticket_bp
from routes.sponsors import sponsors_bp
from routes.about import about_bp
from routes.ticketpayment import ticketpayment_bp
import os

app = Flask(__name__)

app.secret_key = os.getenv('SECRET_KEY')

app.register_blueprint(index_bp)
app.register_blueprint(contact_bp)
app.register_blueprint(register_bp)
app.register_blueprint(ticket_bp)
app.register_blueprint(sponsors_bp)
app.register_blueprint(about_bp)
app.register_blueprint(login_bp)
app.register_blueprint(logout_bp)
app.register_blueprint(ticketpayment_bp)

if __name__ =="__main__":
    app.run(debug=True)