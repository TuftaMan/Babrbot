import tiktoken
import pandas as pd
import ast
from scipy import spatial # вычисляет сходство векторов

from gpt.model import client, GPT_MODEL


embeddings_path = 'irkutsk_embeddings.csv'

df = pd.read_csv(embeddings_path)

# Конвертируем наши эмбединги из строк в списки
df['embedding'] = df['embedding'].apply(ast.literal_eval)

EMBEDDING_MODEL = "text-embedding-ada-002"

#Функция поиска
async def strings_ranked_by_relatedness(
    query: str,
    df: pd.DataFrame,
    relatedness_fn=lambda x, y: 1 - spatial.distance.cosine(x, y), # функция схожести, косинусное расстояние
    top_n: int = 300):
  # Отправляем в OpenAI API пользовательский запрос для токенизации
  query_embedding_response = await client.embeddings.create(
      model=EMBEDDING_MODEL,
      input=query,
  )
  # Получен токенизированный пользовательский запрос
  query_embedding = query_embedding_response.data[0].embedding

  # Сравниваем пользовательский запрос с каждой токенизированной строкой DataFrame
  strings_and_relatednesses = []
  for i, row in df.iterrows():
      name = str(row.get('name', '') or '')
      description = str(row.get('description', '') or '')
      adress = str(row.get('adress', '') or '')
      time = str(row.get('time', '') or '')

      details = []
      if adress:
        details.append(f"Адрес: {adress}")
      if time:
        details.append(f"Время работы: {time}")

      if details:
        text = f"{name} — {description} ({', '.join(details)})"
      else:
        text = f"{name} — {description}"
      strings_and_relatednesses.append((text, relatedness_fn(query_embedding, row['embedding'])))

  # Сортируем по убыванию схожести полученный список
  strings_and_relatednesses.sort(key=lambda x: x[1], reverse=True)

  # Преобразовываем наш список в кортеж из списков
  strings, relatednesses = zip(*strings_and_relatednesses)

  # Возвращаем n лучших результатов
  return strings[:top_n], relatednesses[:top_n]

async def num_tokens(text: str, model: str = GPT_MODEL):
  encoding = tiktoken.encoding_for_model(model)
  return len(encoding.encode(text))

# Функция формирования запроса к chatGPT по пользовательскому вопросу и базе знаний
async def query_message(
    query: str,
    df: pd.DataFrame,
    model: str,
    token_budget: int):

    #"""Возвращает сообщение для GPT с соответствующими исходными текстами, извлеченными из фрейма данных (базы знаний)."""
    strings, relatednesses = await strings_ranked_by_relatedness(query, df) # функция ранжирования базы знаний по пользовательскому запросу
    # Шаблон инструкции для chatGPT
    message = "Ты — ассистент, который отвечает на вопросы о городе Иркутске. Используй приведённые данные из таблицы про заведения, достопримечательности Иркутска, а также будь готов ответить на вопросы про город Иркутск, рассказать его факты. Если ответа нет в базе, скажи: 'Я не смог найти ответ.'\n\n"
    question = f'\n\nQuestion: {query}'
    # Добавляем к сообщению для chatGPT релевантные строки из базы знаний, пока не выйдем за допустимое число токенов
    for string in strings:
        next_article = f'Источник:\n"""\n{string}\n"""\n\n'
        if (await num_tokens(message + next_article + question, model=model) > token_budget):
            break
        else:
            message += next_article
    return message + question


async def ask(
    query: str,
    df: pd.DataFrame = df,
    model:  str = GPT_MODEL,
    token_budget: int = 4096 - 500,
    print_message: bool = False,):
    """Отвечает на вопрос, используя GPT и базу знаний."""
    # Формируем сообщение к chatGPT (функция выше)
    message = await query_message(query, df, model=model, token_budget=token_budget)
    # Если параметр True, то выводим сообщение
    if print_message:
      print(message)
    messages = [
        {"role": "system", "content": "Отвечай только на основе базы знаний. Названия заведений приводи полностью и в неизменённом виде. Если просят посоветовать что-то случайное, не бойся выбрать что-то случайное из базы знаний по этой теме"},
        {"role": "user", "content": message}
    ]
    response = await client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0
    )
    response_message = response.choices[0].message.content
    return response_message