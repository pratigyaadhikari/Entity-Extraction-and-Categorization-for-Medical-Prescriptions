from flask import Blueprint, render_template, request, make_response
import csv
import io
from .logic import extract_entities

bp = Blueprint("main", __name__)

@bp.route("/")
def upload():
    return render_template("upload.html")

@bp.route("/process", methods=["POST"])
def process():
    if "file" not in request.files:
        return "No file uploaded."
    
    file = request.files["file"]

    text = None
    for enc in ["utf-8", "utf-16", "latin1"]:
        try:
            text = file.read().decode(enc).lower()
            break
        except UnicodeDecodeError:
            file.seek(0)
            continue

    if text is None:
        return "Could not decode file. Please use UTF-8, UTF-16, or Latin-1 encoded text files."

    results = extract_entities(text)

    # Save results to session or pass to template
    # Here, pass directly to template
    return render_template(
    "result.html",
    category=results["category"],
    medicines="\n".join(results["medicines"]) if results["medicines"] else "None",
    dosages="\n".join(results["dosages"]) if results["dosages"] else "None",
    instructions="\n".join(results["instructions"]) if results["instructions"] else "None",
    precautions="\n".join(results["precautions"]) if results["precautions"] else "None"
)



@bp.route("/download_csv", methods=["POST"])
def download_csv():
    data = request.form

    # Create CSV in memory
    si = io.StringIO()
    cw = csv.writer(si)

    cw.writerow(["Field", "Value"])
    cw.writerow(["Category", data.get("category", "")])
    cw.writerow(["Medicines", data.get("medicines", "")])
    cw.writerow(["Dosages", data.get("dosages", "")])
    cw.writerow(["Instructions", data.get("instructions", "")])
    cw.writerow(["Precautions", data.get("precautions", "")])

    output = make_response(si.getvalue())  # <- Make sure this aligns properly!
    output.headers["Content-Disposition"] = "attachment; filename=analysis_result.csv"
    output.headers["Content-type"] = "text/csv"
    return output

