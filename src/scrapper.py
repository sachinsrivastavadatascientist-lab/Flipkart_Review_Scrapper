import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


import requests
import pandas as pd
from bs4 import BeautifulSoup as bs4
from urllib.request import urlopen
import logging
import os
import time
import sys
import random
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from fake_useragent import UserAgent
from src.logger import logging
from src.exception import CustomException

# ---------- DRIVER CONFIG ----------
options = Options()
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_argument("--disable-infobars")
options.add_argument("--start-maximized")
options.add_argument(f"user-agent={UserAgent().random}")

driver = webdriver.Chrome(options=options)



class Scrapper:
    def __init__(self):
        self.clean_reviews = []
        self.clean_ratings = []
        self.clean_names = []
        self.clean_city = []
        self.clean_date = []
        self.clean_comment =[]
        self.clean_Model=[]

    def get_page_html(self,url):
        try:
            driver.get(url)

            WebDriverWait(driver, 10).until(
                lambda drv: drv.execute_script("return document.readyState") == "complete"
               )

            time.sleep(2 + random.random()*2)   # anti-block smart delay
            return bs4(driver.page_source, "html.parser")

        except Exception as e:
            raise CustomException(e, sys)
              
    
    
    def information_scrapper(self,target_page_html,Model):
        try:
            review_blocks = target_page_html.find_all("div", {"class": "col EPCmJX Ma1fCG"})

            for rb in review_blocks:

                # ---------------- REVIEW TEXT ----------------
                review_text = rb.find("div", {"class": "ZmyHeo"})
                self.clean_reviews.append(review_text.get_text(strip=True) if review_text else None)

                # ---------------- RATING ----------------
                rating_div = rb.find("div", {"class": "XQDdHH Ga3i8K"})
                self.clean_ratings.append(rating_div.get_text(strip=True) if rating_div else None)

                # ---------------- NAME ----------------
                name_div = rb.find("p", {"class": "_2NsDsF AwS1CA"})
                self.clean_names.append(name_div.get_text(strip=True) if name_div else None)

                # ---------------- CITY ----------------
                city_div = rb.find("p", {"class": "MztJPv"})
                if city_div:
                    spans = city_div.find_all("span")
                    if len(spans) > 1:
                        city = spans[-1].get_text(strip=True).replace(",", "")
                        self.clean_city.append(city)
                    else:
                        self.clean_city.append(None)
                else:
                    self.clean_city.append(None)

                # ---------------- DATE ----------------
                date_div = rb.find("p", {"class": "_2NsDsF"})
                self.clean_date.append(date_div.get_text(strip=True) if date_div else None)
                
                #________________REVIEW_COMMENT_____________________________
                comment = rb.find("p",{"class":"z9E0IG"})
                self.clean_comment.append(comment.get_text(strip=True) if comment else None)

                #----------------Model--------------------------------------------
                self.clean_Model.append(Model)

            return True 
        except Exception as e:
             raise CustomException(e,sys) 

    def initate_Scrapping(self,product_name):
        try:

            logging.info("intiated_scrapping_block")
        
            flipkart_url = "https://www.flipkart.com/search?q=" + product_name
            flipkart_page_html = self.get_page_html(flipkart_url)

            bigbox = flipkart_page_html.find_all("div", {"class":"tUxRFH"})

            

            for i in bigbox:
                
                logging.info("iterating product_box")
                title_tag = i.find("div", {"class": "KzDlHZ"})
                Model = title_tag.get_text(strip=True)
                productlink = "https://www.flipkart.com" + i.a['href']
                print("\nProduct Link:",productlink)

                time.sleep(2)   # Delay to avoid 429

                product_page_base_html = self.get_page_html(productlink)

                box = product_page_base_html.find_all("div", {"class": "col pPAw9M"})

                url = "https://www.flipkart.com" + box[0].a['href']
                url = url.split("&aid=")[0]
    
                time.sleep(2)   # Delay for review page

                product_review_page_html = self.get_page_html(url)

                smallbox = product_review_page_html.find_all("nav", {"class":"WSL9JP"})
                nav_tag = smallbox[0]
                
                links = nav_tag.find_all('a') 

                for i in links[:-1]:
                    logging.info("scrapping activated")
                    page_url = "https://www.flipkart.com" + i['href']
                    print("Scraping:", page_url)

                    time.sleep(2)   # Delay before every page

                    target_page_html = self.get_page_html(page_url)

                    execution = self.information_scrapper(target_page_html,Model)

            
            return  self.clean_reviews,self.clean_ratings,self.clean_names,self.clean_city,self.clean_date,self.clean_comment,self.clean_Model
        except Exception as e:
             raise CustomException(e,sys)    

    


if __name__ =="__main__":
  obj = Scrapper()
  clean_reviews,clean_ratings,clean_names,clean_city,clean_date,clean_comment,clean_Model = obj.initate_Scrapping("iphone12pro")

  records = []
  for i in range(len(clean_reviews)):
        record = {
                "review": clean_reviews[i],
                "rating": clean_ratings[i],
                "name": clean_names[i],
                "city": clean_city[i],
                "date": clean_date[i],
                "comment": clean_comment[i],
                "model": clean_Model[i]
            }
        records.append(record)
        df = pd.DataFrame(records)
        csv_path = os.path.join(os.getcwd(), "output.csv")
        df.to_csv(csv_path, index=False, encoding="utf-8")


  print(len(clean_reviews))


       