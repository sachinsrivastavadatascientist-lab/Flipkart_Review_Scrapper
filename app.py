from flask import Flask, render_template, request
from src.scrapper import Scrapper  # your existing class
from src.upload_data import upload_data  # for saving CSV & Mongo
from src.logger import logging
from src.exception import CustomException
import sys


app = Flask(__name__)

@app.route("/")
def home():
    try:
        return render_template("home.html")
    except Exception as e:
            raise CustomException(e, sys)

@app.route("/search", methods=["POST"])
def search():
    try:
        product_name = request.form["product_name"]

        obj = Scrapper()
        clean_reviews, clean_ratings, clean_names, clean_city, clean_date, clean_comment, Model = obj.initate_Scrapping(product_name)

        obj_2 = upload_data()
        csv_path,mongo_status = obj_2.initate_upload_data(clean_reviews,clean_ratings,clean_names,clean_city,clean_date,clean_comment,Model)

        data = zip(clean_reviews, clean_ratings, clean_names, clean_city, clean_date, clean_comment, Model)

        return render_template("results.html", data=data, product_name=product_name)
    except Exception as e:
            raise CustomException(e, sys)

if __name__ == "__main__":
    app.run(debug=True)
