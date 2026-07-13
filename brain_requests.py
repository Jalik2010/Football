import os
from dotenv import load_dotenv
from openai import OpenAI

# Загружаем переменные окружения из файла .env
load_dotenv()

# Достаем ключ
client = OpenAI(api_key=os.getenv("OPENAI_TOKEN"))
MODEL = "gpt-4o-mini"


def ask(prompt):
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Ты — строгий футбольный дата-аналитик. Отвечай только по делу."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2, # Низкая температура для логичности и предсказуемости
            max_tokens=150
        )
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        print(f"❌ Ошибка OpenAI API: {e}")
        return "Ошибка LLM"