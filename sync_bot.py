import requests
from bs4 import BeautifulSoup
from html import unescape
from CONSTANTS import token


"""фунция проверки состояния бота
выдает инфо про бота и его состояние
(обычный запрос не асинхронный)"""


def getMe() -> None:
    method = "getMe"
    url = f"https://api.telegram.org/bot{token}/{method}"
    try:

        response = requests.get(url)
        print("status:", response.status_code)
        if response.status_code == 200:
            respond = response.json()
            print("bot info:")
            print(respond)
        else:
            print("failed with:", response.text)

    except requests.exceptions.RequestException as exeption:
        print("error:", exeption)


"""функция получения айди чата(для дебагинга)"""


def get_chat_id() -> int:
    method = "getUpdates"
    url = f"https://api.telegram.org/bot{token}/{method}"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            respond = response.json()
            for update in respond["result"]:
                chat_id = update["message"]["chat"]["id"]
                print(chat_id)

    except requests.exceptions.RequestException as exeption:
        print("eror:", exeption)
    return 0


"""не асинхронная функция отправки сообщения
передает chat id и текст сообщения"""


def send_message(chat_id: int, text: str) -> None:
    method = "sendMessage"
    url = f"https://api.telegram.org/bot{token}/{method}"
    body = {
        "chat_id": chat_id,
        "text": text
    }
    try:

        res = requests.post(url, json=body)
        print(res.status_code)

    except requests.exceptions.RequestException as exeption:
        print("eror:", exeption)


"""не асинхронная функция получения обновлений
делает гет запрос с параметрами боди
и отдает result где лежит самое нажуное """


def get_updates(offset: int | None, timeout: int) -> list[str]:
    method1 = "getUpdates"
    url = f"https://api.telegram.org/bot{token}/{method1}"
    try:
        if offset is not None:
            body = {
                "timeout": timeout,
                "offset": offset
            }
        else:
            body = {
                "timeout": timeout,
            }
        response = requests.get(url, params=body, timeout=30000)
        respond = response.json()
        return respond["result"]

    except requests.exceptions.RequestException as exeption:
        print("error:", exeption)
    return [""]


"""функция получения цитаты с сайта
отправляет гет запрос на страницу (получает html)
через  BeautifulSoup мы ищем нужный нам div с цитатой
отчищаем от штмлевских пробелов и выдаем ее в виде строчки"""


def get_daily_quote() -> str:
    url = "https://www.insightoftheday.com/"
    response = requests.get(url)
    if response.status_code == 200:
        soup = BeautifulSoup(response.content, "html.parser")
        div = soup.find("div", class_="quote")
        if div:
            a = div.find(attrs={"href": True})
            if a:
                img = a.find("img")
                if img:
                    quote = unescape(str(img["alt"]))
                    quote = quote.replace("</p>", " ")
                    quote = quote.replace("<p>", "")
                    quote = quote.replace("<br>", " ")
                    print(quote)
                    return quote
    return ""


def main():
    offset = None
    while True:
        max_updid = offset
        for update in get_updates(offset=offset, timeout=30):
            update_id = update["update_id"]
            chat_id = update["message"]["chat"]["id"]
            text = update["message"]["text"]

            if text == "/quote":
                quote = get_daily_quote()
                send_message(chat_id=chat_id, text=quote)
            else:
                send_message(chat_id, text)

            if max_updid is None:
                max_updid = update_id

            elif max_updid is not None:
                max_updid = max(max_updid, update_id)
            offset = max_updid + 1
