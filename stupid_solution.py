import logging
from requests import *
from sys import *
from time import time
from asyncio import *
import os
from dotenv import load_dotenv


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

load_dotenv()
DB_URL = os.getenv("DB_URL")


def get_tallest_hero(sex, job):
    if not isinstance(sex, str):
        logger.error(f"Неверные входные данные")
        return None
    if not isinstance(job, bool):
        logger.error(f"Неверные входные данные")
        return None

    s = time()
    try:
        logger.info(f"Запрос к {DB_URL}/all.json")
        response = get(DB_URL + "/all.json", timeout=10)
        response.raise_for_status()
    except RequestException as e:
        logger.error(f"Ошибка при выполнении HTTP-запроса: {e}")
        return None
    except Exception as e:
        logger.error(f"Неожиданная ошибка при запросе: {e}")
        return None

    e = time()
    logger.info(f"Запрос выполнен за {e - s:.2f} сек.")

    try:
        heroes = response.json()
    except ValueError as e:
        logger.error(f"Ошибка разбора JSON: {e}")
        return None

    if not isinstance(heroes, list) or not heroes:
        logger.warning("Ответ не является списком или список пуст")
        return None

    cand = None
    cand_size = 0.0

    for hero in heroes:
        try:
            gender = hero.get("appearance", {}).get("gender")
            work_base = hero.get("work", {}).get("base")
            occupation = hero.get("work", {}).get("occupation")
        except Exception as e:
            logger.debug(f"Пропуск героя без нужных полей: {e}")
            continue

        if ((work_base == "-" and occupation) != job) and (gender == sex):
            try:
                height_field = hero["appearance"]["height"][1]
                parts = height_field.split()
                if len(parts) < 2:
                    logger.debug(f"Некорректный формат роста для героя: {height_field}")
                    continue
                if parts[1] == "cm":
                    size = float(parts[0]) * 0.01
                else:
                    size = float(parts[0])
            except (IndexError, KeyError, ValueError, TypeError) as e:
                logger.warning(f"Не удалось извлечь рост героя: {e}, данные: {hero.get('appearance', {}).get('height')}")
                continue

            logger.debug(f"Обработан герой с ростом {size} м")
            if size > cand_size:
                cand_size = size
                cand = hero

    if cand is None:
        logger.warning(f"Не найдено героев, удовлетворяющих условиям (пол={sex}, job={job})")
        return None

    logger.info(f"Найден самый высокий герой: {cand.get('name')} (рост {cand_size:.2f} м)")
    return cand


if __name__ == "__main__":
    res = get_tallest_hero("Male", True)
    if res:
        print(res)
    else:
        logger.info("Результат отсутствует")