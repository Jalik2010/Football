import pandas as pd

# 1. Загружаем данные
df = pd.read_csv('La_liga_2019_20_events.csv', low_memory=False)
df['timestamp'] = pd.to_datetime(df['timestamp'])

# 2. Сортируем по времени
df = df.sort_values('timestamp')

# 3. Считаем паузу между событиями
df['time_diff'] = df['timestamp'].diff()

# 4. Если пауза больше 2 часов, считаем, что начался новый матч
# Создаем новый ID матча: просто суммируем количество таких пауз
df['match_id'] = (df['time_diff'] > pd.Timedelta(hours=2)).cumsum()

# 5. Проверяем, что получилось
print("--- Сколько матчей мы нашли? ---")
print(f"Всего матчей: {df['match_id'].nunique()}")
print("Количество строк в первых 5 матчах:")
print(df.groupby('match_id').size().head())