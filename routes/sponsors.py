from flask import Blueprint, render_template, request, flash, redirect, url_for

sponsors_bp = Blueprint("sponsors", __name__)

SPONSORSHIP_PACKAGES = [
    {"name": "Most Valuable Sponsor", "range": "₦3M – ₦5M"},
    {"name": "All Star Sponsor", "range": "₦800K – ₦2M"},
    {"name": "Associate Sponsor", "range": "₦300K – ₦750K"},
    {"name": "Technical Sponsor", "range": "₦100K – ₦250K"},
]


@sponsors_bp.route("/sponsors", methods=["GET", "POST"])
def sponsors():
    if request.method == "POST":
        package_name = request.form.get("package_name", "").strip()
        company_name = request.form.get("company_name", "").strip()
        contact_name = request.form.get("contact_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        message = request.form.get("message", "").strip()

        if not all([package_name, company_name, contact_name, email, phone]):
            flash("Please complete all required sponsor information fields.", "danger")
            return redirect(url_for("sponsors.sponsors"))

        selected_package = next(
            (pkg for pkg in SPONSORSHIP_PACKAGES if pkg["name"].lower() == package_name.lower()),
            None
        )

        if not selected_package:
            flash("Please choose a valid sponsorship package.", "danger")
            return redirect(url_for("sponsors.sponsors"))

        flash(
            f"Thank you {contact_name}! Your sponsorship request for {selected_package['name']} has been received. We will contact you shortly.",
            "success"
        )
        return redirect(url_for("sponsors.sponsors"))

    return render_template("sponsors.html", sponsorship_packages=SPONSORSHIP_PACKAGES)