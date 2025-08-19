import os
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()

GPT_MODEL = 'gpt-3.5-turbo'
api_key = os.getenv('OPENAI_API_KEY')

client = AsyncOpenAI(
    api_key=api_key,  # должно быть OPENAI_API_KEY, но пусть будет так
    base_url="https://api.vsegpt.ru/v1"  # если ты используешь VseGPT
)