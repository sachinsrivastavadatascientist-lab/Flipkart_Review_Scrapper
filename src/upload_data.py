import logging
import os
import time
import sys
from src.logger import logging
from src.exception import CustomException
from src.scrapper import Scrapper
from dataclasses import dataclass
from src.constants import DATASET_FOLDER
import pandas as pd
from pymongo.mongo_client import MongoClient

from dotenv import load_dotenv
load_dotenv()

from src.exception import CustomException


os.environ["MONGO_DB_URL"] = os.getenv("MONGO_DB_URL")
os.environ["MONGO_COLLECTION_NAME"] = os.getenv("MONGO_COLLECTION_NAME")
os.environ["MONGO_DATABASE_NAME"] = os.getenv("MONGO_DATABASE_NAME")

@dataclass
class Upload_dataConfig:
    data_dir = os.path.join(os.getcwd(), DATASET_FOLDER)   # Create dynamic full path


class upload_data:
    def __init__(self):
        self.upload_dataconfig = Upload_dataConfig()

    def get_dataframe(self,records):
       try: 

        df = pd.DataFrame(records)
        Dataset_dir = self.upload_dataconfig.data_dir
        os.makedirs(Dataset_dir, exist_ok=True)
        csv_path = os.path.join(Dataset_dir, "flipkart_reviews.csv")
        df.to_csv(csv_path, index=False, encoding="utf-8")
        print("csv saved sucessfully")

        return csv_path
       
       except Exception as e:
             raise CustomException(e,sys)    
       
    def get_mongo_url(self, records):
      try:
        import certifi

        client = MongoClient(os.getenv("MONGO_DB_URL"), tlsCAFile=certifi.where())

        db = client[os.getenv("MONGO_DATABASE_NAME")]
        collection = db[os.getenv("MONGO_COLLECTION_NAME")]
 
        collection.insert_many(records)
        print("Uploaded Dataset Successfully")

        return True
      except Exception as e:
             raise CustomException(e,sys)    

               
        
    def initate_upload_data(self,clean_reviews = [],
                                clean_ratings = [],
                                clean_names = [],
                                clean_city = [],
                                clean_date = [],
                                clean_comment = [],
                                Model = []):  
        try:
            records = []
            for i in range(len(clean_reviews)):
                record = {
                    "review": clean_reviews[i],
                    "rating": clean_ratings[i],
                    "name": clean_names[i],
                    "city": clean_city[i],
                    "date": clean_date[i],
                    "comment": clean_comment[i],
                    "model": Model[i]
                }
                records.append(record)
            
            csv_path = self.get_dataframe(records)

            mongo_upload_status = self.get_mongo_url(records)
            return csv_path,mongo_upload_status
        except Exception as e:
             raise CustomException(e,sys)    

