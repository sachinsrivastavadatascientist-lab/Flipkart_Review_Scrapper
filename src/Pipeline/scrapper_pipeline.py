from src.scrapper import Scrapper
from src.upload_data import upload_data

if __name__ =="__main__":
  obj = Scrapper()
  clean_reviews,clean_ratings,clean_names,clean_city,clean_date,clean_comment,Model = obj.initate_Scrapping("iphone12pro")

  obj_2 = upload_data()
  csv_path,mongo_status = obj_2.initate_upload_data(clean_reviews,clean_ratings,clean_names,clean_city,clean_date,clean_comment,Model)

  print(csv_path)