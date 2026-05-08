import logging
from requests import *
from sys import *
from time import time
from asyncio import *
import os
from dotenv import load_dotenv

from stupid_solution import get_tallest_hero
import main_solution as ms

ms.get_tallest_hero("Male", True)
