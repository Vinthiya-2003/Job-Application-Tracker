from flask import Flask, render_template, redirect, url_for, request
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///applications.db'
db = SQLAlchemy(app)

# Model
class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    job_title = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="applied")

# Form
class ApplicationForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired()])
    email = StringField("Email", validators=[DataRequired(), Email()])
    job_title = StringField("Job Title", validators=[DataRequired()])
    status = SelectField("Status", choices=[("applied", "Applied"), ("shortlisted", "Shortlisted"), ("rejected", "Rejected")])
    submit = SubmitField("Save")

@app.route("/", methods=["GET", "POST"])
def index():
    form = ApplicationForm()
    if form.validate_on_submit():
        new_app = Application(
            name=form.name.data,
            email=form.email.data,
            job_title=form.job_title.data,
            status=form.status.data
        )
        db.session.add(new_app)
        db.session.commit()
        return redirect(url_for("index"))
    
    status_filter = request.args.get("status")
    if status_filter:
        applications = Application.query.filter_by(status=status_filter).all()
    else:
        applications = Application.query.all()
    return render_template("index.html", form=form, applications=applications)

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    application = Application.query.get_or_404(id)
    form = ApplicationForm(obj=application)
    if form.validate_on_submit():
        application.name = form.name.data
        application.email = form.email.data
        application.job_title = form.job_title.data
        application.status = form.status.data
        db.session.commit()
        return redirect(url_for("index"))
    return render_template("edit.html", form=form)

@app.route("/delete/<int:id>")
def delete(id):
    application = Application.query.get_or_404(id)
    db.session.delete(application)
    db.session.commit()
    return redirect(url_for("index"))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
