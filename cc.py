from flask import Flask, request, redirect, url_for, render_template
from datetime import datetime, timedelta

app = Flask(__name__)
RECORDS_FILE = "records.txt"


# Load entries
def load_records():
    try:
        with open(RECORDS_FILE, "r") as f:
            lines = f.readlines()
            records = []
            for line in lines:
                parts = line.strip().split("|")
                if len(parts) == 3:   # Only include valid lines
                    records.append(parts)
            return records
    except FileNotFoundError:
        return []


# Save a new entry
def save_record(type_, desc, date):
    with open(RECORDS_FILE, "a") as f:
        f.write(f"{type_}|{desc}|{date}\n")


@app.route("/")
def index():
    records = load_records()
    today = datetime.now().date()
    past_30 = today - timedelta(days=30)

    # Separate by type and filter past 30 days
    purchases = [r for r in records if r[0] == "Purchase" and datetime.strptime(r[2], "%Y-%m-%d").date() >= past_30]
    plans = [r for r in records if r[0] == "Plan"]

    return render_template("index.html", purchases=purchases, plans=plans)


@app.route("/add")
def add_entry_form():
    return render_template("add_post.html")


@app.route("/save", methods=["POST"])
def save_entry():
    type_ = request.form.get("type")
    desc = request.form.get("desc")
    date = str(datetime.now().date())  # Auto-date
    if type_ and desc:
        save_record(type_, desc, date)
    return redirect(url_for("index"))
@app.route("/delete/<int:index>", methods=["POST"])
def delete_entry(index):
    records = load_records()
    if 0 <= index < len(records):
        records.pop(index)
        # Rewrite the file with remaining records
        with open(RECORDS_FILE, "w") as f:
            for r in records:
                f.write("|".join(r) + "\n")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
