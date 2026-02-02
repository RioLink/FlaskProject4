import os
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

basedir = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(basedir, "instance", "app.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
migrate = Migrate(app, db)


class CarBrand(db.Model):
    __tablename__ = "car_brand"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)

    country = db.Column(db.String(80))

    models = db.relationship(
        "CarModel",
        back_populates="brand",
        cascade="all, delete-orphan"
    )


class CarModel(db.Model):
    __tablename__ = "car_model"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)

    brand_id = db.Column(db.Integer, db.ForeignKey("car_brand.id"), nullable=False)
    brand = db.relationship("CarBrand", back_populates="models")

    year_from = db.Column(db.Integer)


@app.route("/")
def home():
    return "OK. Go to /seed or /brands"


@app.route("/seed")
def seed():
    if CarBrand.query.count() > 0:
        return "Seed already done. Go to /brands"

    toyota = CarBrand(name="Toyota")
    bmw = CarBrand(name="BMW")
    tesla = CarBrand(name="Tesla")

    db.session.add_all([toyota, bmw, tesla])
    db.session.flush()

    db.session.add_all([
        CarModel(name="Corolla", brand_id=toyota.id),
        CarModel(name="Camry", brand_id=toyota.id),
        CarModel(name="X5", brand_id=bmw.id),
        CarModel(name="3 Series", brand_id=bmw.id),
        CarModel(name="Model 3", brand_id=tesla.id),
        CarModel(name="Model Y", brand_id=tesla.id),
    ])

    db.session.commit()
    return "Seed done! Go to /brands"


@app.route("/brands")
def brands():
    brands = CarBrand.query.options(db.joinedload(CarBrand.models)).all()
    return render_template("brands.html", brands=brands)


if __name__ == "__main__":
    os.makedirs(os.path.join(basedir, "instance"), exist_ok=True)
    app.run(debug=True)
