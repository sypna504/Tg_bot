from async_bot import get_updates, send_message
from async_bot import get_headlines_news, get_headlines_news_tech
from async_bot import get_headlines_us_buisnes, get_weather
from sync_bot import get_daily_quote
import aiohttp
import asyncio
from enum import Enum


class UserStatus(str, Enum):
    WAITING_FOR_CITY = "waiting_for_city"


user_stats: dict[int, UserStatus] = {}


async def main():
    async with aiohttp.ClientSession() as session:
        offset = None
        while True:
            updates = await get_updates(session=session,
                                        offset=offset,
                                        timeoute=30)
            max_updid = offset

            for update in updates:
                update_id = update["update_id"]
                chat_id = update["message"]["chat"]["id"]
                text = update["message"]["text"]
                user_id = update["message"]["from"]["id"]

                status = user_stats.get(user_id)
                if status == UserStatus.WAITING_FOR_CITY:
                    city = text
                    user_stats.pop(user_id, None)
                    print(city)
                    weather = await get_weather(session, city)
                    await send_message(chat_id, weather, session)
                    continue
                else:

                    if text == "/quote":
                        quote = await asyncio.to_thread(get_daily_quote)
                        await send_message(chat_id, quote, session)

                    elif text == "/headlines":
                        gener, tech, busines = await asyncio.gather(
                            get_headlines_news(session),
                            get_headlines_news_tech(session),
                            get_headlines_us_buisnes(session),
                        )
                        news = ("general news: \n" + gener + "\n\n" +
                                "tech news:" + tech + "\n\n" +
                                "bussines news:" + busines + "\n\n")
                        await send_message(chat_id, news, session)
                    elif text == "/weather":
                        mess = "для какого города вы хотите увидеть погоду?"
                        await send_message(chat_id, mess, session)
                        user_stats[user_id] = UserStatus.WAITING_FOR_CITY
                    else:
                        await send_message(chat_id, text, session)

                    if max_updid is None:
                        max_updid = update_id

                    elif max_updid is not None:
                        max_updid = max(max_updid, update_id)
                    offset = max_updid + 1

asyncio.run(main())
