import aiohttp
from CONSTANTS import token, NEWS_API_KEY, WEATHER_API_KEY

"""ассинхронная функция отправки сообщения
передает в пост запросе чат айди и текст сообщения """


async def send_message(chat_id: int,
                       text: str,
                       session: aiohttp.ClientSession) -> None:
    body = {
        "chat_id": chat_id,
        "text": text
    }
    method = "sendMessage"
    url = f"https://api.telegram.org/bot{token}/{method}"
    async with session.post(url=url, data=body) as response:
        print("status:", response.status)
        print(await response.text())

"""функция получения обновлений
начинает с оффсета равного update_id
ждет запроса 30 секунд потом оффается из за таймаута
получает данные из апишки
(result там хранится все самое нужное(chat_id,text,username и тд))"""


async def get_updates(session: aiohttp.ClientSession,
                      timeoute: int,
                      offset: int | None
                      ) -> list[str]:

    if offset is not None:
        body = {
            "timeout": timeoute,
            "offset": offset
        }
    else:
        body = {
            "timeout": timeoute
        }
    method1 = "getUpdates"
    url = f"https://api.telegram.org/bot{token}/{method1}"
    timeout = aiohttp.ClientTimeout(total=30)
    async with session.get(url=url, params=body, timeout=timeout) as response:
        respond = await response.json()
        if len(respond) == 0:
            return []
        else:
            return respond["result"]


"""функция получения бизнес новостей сша
делает запрос на newsapi
если код запроса ok и длинна ответа не равна 0(есть новости и запрос дошел)
то передает название, описание,ссылку (если все это есть в ответе)
потом собирает это все в одну строчку"""


async def get_headlines_us_buisnes(session: aiohttp.ClientSession) -> str:
    url = ("https://newsapi.org/v2/top-headlines?country=us" +
           f"&category=business&apiKey={NEWS_API_KEY}")
    timeout = aiohttp.ClientTimeout(total=30)
    async with session.get(url=url, timeout=timeout) as response:
        respond = await response.json()
        print(respond)
        print(respond["status"])
        if respond["status"] == "ok" and respond["totalResults"] != 0:
            if respond["articles"][0]["title"] is not None:
                title = respond["articles"][0]["title"]
            else:
                title = ""

            if respond["articles"][0]["description"] is not None:
                description = respond["articles"][0]["description"]
            else:
                description = ""

            if respond["articles"][0]["url"] is not None:
                url = respond["articles"][0]["url"]
            else:
                url = ""
            new = (title + description + url)
            return new
        else:
            return "Сейчас пока нет новостей"


"""тоже самое что и для прошлой функции только новости технические"""


async def get_headlines_news_tech(session: aiohttp.ClientSession) -> str:
    url = ("https://newsapi.org/v2/top-headlines?" +
           f"sources=techcrunch&apiKey={NEWS_API_KEY}")
    timeout = aiohttp.ClientTimeout(total=30)
    async with session.get(url=url, timeout=timeout) as response:
        respond = await response.json()
        print(respond)
        print(respond["status"])
        if respond["status"] == "ok" and respond["totalResults"] != 0:
            if respond["articles"][0]["title"] is not None:
                title = respond["articles"][0]["title"]
            else:
                title = ""

            if respond["articles"][0]["description"] is not None:
                description = respond["articles"][0]["description"]
            else:
                description = ""

            if respond["articles"][0]["url"] is not None:
                url = respond["articles"][0]["url"]
            else:
                url = ""
            new = (title + description + url)
            return new
        else:
            return "cейчас пока нет новостей"

"""тоже самое что и для прошлых двух функций только новости обычне"""


async def get_headlines_news(session: aiohttp.ClientSession) -> str:
    url = ("https://newsapi.org/v2/everything?domains=" +
           f"wsj.com&apiKey={NEWS_API_KEY}")
    timeout = aiohttp.ClientTimeout(total=30)
    async with session.get(url=url, timeout=timeout) as response:
        respond = await response.json()
        print(respond)
        print(respond["status"])
        if respond["articles"][-1]["title"] is not None:
            title = respond["articles"][-1]["title"]
        else:
            title = ""

        if respond["articles"][-1]["description"] is not None:
            description = respond["articles"][-1]["description"]
        else:
            description = ""

        if respond["articles"][-1]["url"] is not None:
            url = respond["articles"][-1]["url"]
        else:
            url = ""
        new = (title + description + url)
        return new

"""функция получения погоды
выдает температуру описание погоды закат рассвет
(на самом деле очень много параметров погоды там есть)
также клеит все в одну строку"""


async def get_weather(session: aiohttp.ClientSession, city: str) -> str:
    url = ("http://api.weatherstack.com/current?" +
           f"access_key={WEATHER_API_KEY}&query={city}")
    timeout = aiohttp.ClientTimeout(total=30)
    try:
        async with session.get(url=url, timeout=timeout) as response:
            if response.status == 404:
                return "Город не найден"
            if response.status != 200:
                return "Неизвестная ошибка"

            respond = await response.json()
            respond = respond["current"]

            if isinstance(respond, dict) and respond.get("error"):
                return "Город не найден"

            print(respond)
            if respond is not None:
                temp = str(respond["temperature"])
                desc = str(respond["weather_descriptions"])
                astro = respond["astro"]
                sunrise = str(astro["sunrise"])
                sunset = str(astro["sunset"])

                res = ("temp: " + temp + "\n\n" +
                       "description: " + desc + "\n\n" +
                       "astro: " + sunrise + " " + sunset + "\n\n")
                return res
    except aiohttp.ClientError:
        return "unknown error"
    return ""
