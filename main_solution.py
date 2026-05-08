import asyncio
import logging
import os
from dotenv import load_dotenv
import requests_async

logging.basicConfig(
    level=logging.WARN,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

load_dotenv()
DB_URL = os.getenv("DB_URL")

async def fetch_hero(hero_id, out_queue):
    full_url = f"{DB_URL}/id/{hero_id}.json"
    try:
        logger.debug(f"Загрузка героя {hero_id} с {full_url}")
        resp = await requests_async.get(full_url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        await out_queue.put(data)
        logger.info(f"Герой {hero_id} успешно загружен")
    except requests_async.exceptions.Timeout:
        logger.error(f"Таймаут при загрузке героя {hero_id}")
    except requests_async.exceptions.HTTPError as e:
        logger.error(f"HTTP ошибка для героя {hero_id}: {e.response.status_code}")
    except requests_async.exceptions.RequestException as e:
        logger.error(f"Ошибка сети при загрузке героя {hero_id}: {e}")
    except ValueError as e:
        logger.error(f"Ошибка парсинга JSON для героя {hero_id}: {e}")
    except Exception as e:
        logger.exception(f"Неожиданная ошибка при загрузке героя {hero_id}: {e}")

async def find_tallest(in_queue, sex, job):
    cand = None
    cand_size = 0

    while True:
        hero = await in_queue.get()
        if hero is None:
            break

        try:
            if "work" not in hero or "appearance" not in hero:
                logger.warning(f"Герой {hero.get('id', 'unknown')} пропущен: отсутствуют ключи work или appearance")
                continue

            if ((hero["work"]["base"] == "-" and hero["work"]["occupation"]) != job) \
                    and (hero["appearance"]["gender"] == sex):
                size_str = hero["appearance"]["height"][1]
                size_parts = size_str.split()
                if len(size_parts) < 2:
                    logger.warning(f"Некорректный формат роста героя {hero.get('id')}: '{size_str}'")
                    continue

                if size_parts[1] == "kg":
                    logger.debug(f"{hero['id']} {size_parts}")
                if size_parts[1] == "cm":
                    size = float(size_parts[0]) * 0.01
                else:
                    size = float(size_parts[0])

                if cand is None:
                    cand = hero
                    cand_size = size
                elif cand_size < size:
                    cand_size = size
                    cand = hero
        except KeyError as e:
            logger.error(f"Отсутствует обязательный ключ {e} у героя {hero.get('id', 'unknown')}")
        except (IndexError, ValueError) as e:
            logger.error(f"Ошибка обработки данных роста героя {hero.get('id', 'unknown')}: {e}")
        except Exception as e:
            logger.exception(f"Неожиданная ошибка при обработке героя {hero.get('id', 'unknown')}: {e}")

    return cand

async def wrapper(sex, job):
    if not isinstance(sex, str):
        logger.error(f"Неверные входные данные")
        return None
    if not isinstance(job, bool):
        logger.error(f"Неверные входные данные")
        return None
    try:
        with open("valid_ids.txt") as f:
            ids = [int(x) for x in f.read().split()]
        logger.info(f"Загружено {len(ids)} ID из valid_ids.txt")
    except FileNotFoundError:
        logger.error("Файл valid_ids.txt не найден")
        return None
    except ValueError as e:
        logger.error(f"Ошибка в содержимом valid_ids.txt: не удалось преобразовать в число - {e}")
        return None
    except Exception as e:
        logger.exception(f"Неожиданная ошибка при чтении valid_ids.txt: {e}")
        return None

    queue = asyncio.Queue()

    task = asyncio.create_task(find_tallest(queue, sex, job))

    for hid in ids:
        await fetch_hero(hid, queue)

    await queue.put(None)
    result = await task
    return result

def get_tallest_hero(sex, job):
    try:
        return asyncio.run(wrapper(sex, job))
    except KeyboardInterrupt:
        logger.info("Операция прервана пользователем")
        return None
    except Exception as e:
        logger.exception(f"Критическая ошибка в asyncio.run: {e}")
        return None

if __name__ == "__main__":
    res = get_tallest_hero("Penis", True)
    if res:
        print(res)
    else:
        print("Герой не найден или произошла ошибка")