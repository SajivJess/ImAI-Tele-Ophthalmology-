from flask import Flask, request, render_template, session
from werkzeug.utils import secure_filename
import os
import csv
import secrets

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)

_model = None


def get_data_dir():
    return os.environ.get("IMAI_DATA_DIR", os.path.join(BASE_DIR, "imai_data"))


def get_model():
    """Lazily load the Keras retinal disease classifier if IMAI_MODEL_PATH is configured."""
    global _model
    model_path = os.environ.get("IMAI_MODEL_PATH", "").strip()
    if _model is None and model_path and os.path.exists(model_path):
        import tensorflow as tf
        _model = tf.keras.models.load_model(model_path)
    return _model


def _evaluate_snellen(form, prefix):
    """Evaluate 5-line Snellen chart entries without treating blank values as passing."""
    l1 = (form.get(f"{prefix}_line1") or "").strip().lower()
    l2 = (form.get(f"{prefix}_line2") or "").strip().lower()
    l3 = (form.get(f"{prefix}_line3") or "").strip().lower()
    l4 = (form.get(f"{prefix}_line4") or "").strip().lower()
    l5 = (form.get(f"{prefix}_line5") or "").strip().lower()

    if l1 != "e" or l2 not in {"fp", "f", "p"}:
        return "Low vision"
    if (
        not l3 or any(ch not in "lped" for ch in l3)
        or not l4 or any(ch not in "pecfd" for ch in l4)
        or not l5 or any(ch not in "edfczp" for ch in l5)
    ):
        return "Near normal vision"
    return "Normal Vision"


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/1session", methods=["POST", "GET"])
def session1():
    return render_template("session1.html")


@app.route("/2session", methods=["POST", "GET"])
def session2():
    if request.method == "POST":
        r_remarks = _evaluate_snellen(request.form, "R")
        session["R_remarks"] = r_remarks
    else:
        r_remarks = session.get("R_remarks")
    l_remarks = session.get("L_remarks")
    return render_template("session2.html", R_remarks=r_remarks, L_remarks=l_remarks)


@app.route("/submit", methods=["POST", "GET"])
def submit():
    if request.method != "POST":
        return "Submit route requires POST", 405

    first_name = (request.form.get("First Name") or "").strip()
    last_name = (request.form.get("Last Name") or "").strip()
    hosp_raw = (request.form.get("hosp") or "").strip()
    fundus = request.files.get("fundus")

    if not first_name or not last_name or not hosp_raw or fundus is None or not fundus.filename:
        return "Missing required patient, hospital, or fundus image fields.", 400

    try:
        age = int(request.form["age"])
        contact = int(request.form["contact"])
    except (KeyError, ValueError):
        return "Invalid numeric age or contact number.", 400

    occupation = str(request.form.get("occupation", ""))
    gender = str(request.form.get("gender", ""))
    prev_eye_surgery = str(request.form.get("prev_eye_surgery", ""))
    existing_ailments = str(request.form.get("existing_ailments", ""))
    high_bp = str(request.form.get("high_bp", ""))
    diabetes = request.form.get("Diabetes")
    chief_complaints = request.form.getlist("Chief complaints")
    email = str(request.form.get("email", ""))
    relative_contact = str(request.form.get("relative_contact", ""))
    existing_doctor = str(request.form.get("existing_doctor", ""))
    family_history = str(request.form.get("family_history", ""))
    glaucoma = str(request.form.get("Glaucoma", ""))
    macular_degeneration = str(request.form.get("Macular Degeneration", ""))

    l_remarks = request.form.get("L_remarks") or session.get("L_remarks")
    r_remarks = request.form.get("R_remarks") or session.get("R_remarks")

    safe_hosp = secure_filename(hosp_raw) or "default_hospital"
    safe_filename = secure_filename(fundus.filename) or "fundus_upload.png"

    base_folder = get_data_dir()
    hosp_folder = os.path.join(base_folder, safe_hosp)
    img_folder = os.path.join(hosp_folder, "fundus_images")
    os.makedirs(img_folder, exist_ok=True)

    file_path = os.path.join(img_folder, safe_filename)
    fundus.save(file_path)

    data = [
        first_name,
        last_name,
        age,
        occupation,
        gender,
        prev_eye_surgery,
        existing_ailments,
        high_bp,
        diabetes,
        chief_complaints,
        contact,
        email,
        relative_contact,
        existing_doctor,
        family_history,
        glaucoma,
        macular_degeneration,
        l_remarks,
        r_remarks,
        hosp_raw,
    ]

    csv_file = os.path.join(hosp_folder, "data.csv")
    file_exists = os.path.isfile(csv_file)
    with open(csv_file, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if not file_exists:
            writer.writerow([
                "First Name",
                "Last Name",
                "Age",
                "Occupation",
                "Gender",
                "Previous eye surgeries",
                "Existing Ailments",
                "High B.P",
                "Diabetes",
                "Chief Complaints",
                "Contact",
                "email",
                "relative_contact",
                "existing_doctor",
                "family_history",
                "Glaucoma",
                "Macular Degeneration",
                "Left eye remarks",
                "Right eye remarks",
                "hosp_name",
            ])
        writer.writerow(data)

    return render_template("submit_page.html")


@app.route("/diagnosis", methods=["POST", "GET"])
def diagnosis():
    if request.method != "POST":
        return "Doctor verification requires POST", 405

    configured_id = os.environ.get("DOCTOR_ACCESS_ID", "").strip()
    if not configured_id:
        return "Doctor diagnosis portal disabled: set DOCTOR_ACCESS_ID in .env", 503

    if (request.form.get("docid") or "").strip() == configured_id:
        return "DOCTOR VERIFIED"
    return "WRONG DOCTOR ID", 401


@app.route("/L_eyetest", methods=["POST", "GET"])
def eyetest():
    return render_template("left_eyetest.html")


@app.route("/R_eyetest", methods=["POST", "GET"])
def R_eyetest():
    if request.method == "POST":
        l_remarks = _evaluate_snellen(request.form, "L")
        session["L_remarks"] = l_remarks
    else:
        l_remarks = session.get("L_remarks")

    return render_template("right_eyetest.html", L_remarks=l_remarks)


if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(debug=debug, host=host, port=port)
