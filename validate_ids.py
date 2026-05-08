from requests import *
import os
from dotenv import load_dotenv

load_dotenv()
url = os.getenv("DB_URL")

f = open("valid_ids.txt", "+a")
for i in range(800):
    if get(f"{url}/id/{i}.json").ok:
        f.write(f"{i} ")