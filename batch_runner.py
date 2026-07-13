import pandas as pd
import time
from freezer import freeze_match_for_llm
import brain_requests as brain

def get_actual_substitutions(match_df, freeze_minute):
    future_df = match_df[match_df['minute'] > freeze_minute]
    subs = future_df[future_df['type_name'] == 'Substitution']
    if subs.empty:
        return "Тренер никого не заменил."
    sub_list = []
    for _, row in subs.iterrows():
        sub_list.append(row['event_player_name'])
    return ", ".join(sub_list)

def run_agent_loop(match_df, freeze_minute, match_num, my_team):
    frozen_snapshot_df = freeze_match_for_llm(match_df, freeze_minute)
    if frozen_snapshot_df.empty:
        return "Нет данных", "Нет данных"
        
    context_text = frozen_snapshot_df.to_markdown(index=False)
    
    prompt = f"""
    Ты — футбольный аналитик. Матч остановлен на {freeze_minute}-й минуте. Данные команды '{my_team}':

    {context_text}

    Кого тренер должен заменить прямо сейчас из-за неэффективности?
    ВНИМАНИЕ: ОТВЕЧАЙ ОЧЕНЬ КРАТКО! МАКСИМУМ 3 ПРЕДЛОЖЕНИЯ. 
    ОБЯЗАТЕЛЬНО ПИШИ ИМЕНА ИГРОКОВ ТОЛЬКО НА АНГЛИЙСКОМ ЯЗЫКЕ (ТОЧНО КАК ОНИ НАПИСАНЫ В ТАБЛИЦЕ)! 
    Имена на русском языке строго запрещены.
    """
    answer = brain.ask(prompt)
    actual_subs = get_actual_substitutions(match_df, freeze_minute)
    return answer, actual_subs

if __name__ == "__main__":
    FILE_PATH = 'La_liga_2019_20_events.csv' 
    
    print("📥 Загрузка данных (это займет пару секунд)...")
    df = pd.read_csv(FILE_PATH, low_memory=False)
    df['is_new_match'] = (df['period'] == 1) & (df['period'].shift(1) != 1)
    df.loc[0, 'is_new_match'] = True 
    df['match_id'] = df['is_new_match'].cumsum()
    
    # === ИНТЕРАКТИВНЫЙ ВЫБОР КОМАНДЫ ===
    teams = sorted(df['team_name'].dropna().unique())
    print("\n🏆 СПИСОК ДОСТУПНЫХ КОМАНД:")
    for i, team in enumerate(teams, 1):
        print(f"{i}. {team}")
        
    while True:
        try:
            team_input = input("\n👉 Введите номер команды (например, 3 для Barcelona): ")
            team_idx = int(team_input) - 1
            if 0 <= team_idx < len(teams):
                MY_TEAM = teams[team_idx]
                break
            else:
                print("❌ Команды с таким номером нет. Попробуйте еще раз.")
        except ValueError:
            print("❌ Пожалуйста, введите числовое значение.")

    print(f"\n✅ Вы выбрали команду: {MY_TEAM}")
    
    # === ИНТЕРАКТИВНЫЙ ВЫБОР МИНУТЫ ===
    user_input = input("⏱ Введите минуту (или несколько через запятую, например: 45, 60, 75): ")
    
    MINUTES_TO_TEST = []
    for m in user_input.split(','):
        if m.strip().isdigit():
            MINUTES_TO_TEST.append(int(m.strip()))
            
    if not MINUTES_TO_TEST:
        print("❌ Вы не ввели числа. По умолчанию берем 60-ю минуту.")
        MINUTES_TO_TEST = [60]
    
    team_df = df[df['team_name'] == MY_TEAM].copy()
    available_matches = team_df['match_id'].unique()
    
    print(f"\n🚀 ЗАПУСК МАССОВОГО СБОРА ДАННЫХ ДЛЯ '{MY_TEAM}' (GPT-4o-mini) 🚀")
    
    for freeze_minute in MINUTES_TO_TEST:
        print(f"\n{'='*50}\n⏱ ЗАМОРОЗКА НА {freeze_minute}-Й МИНУТЕ\n{'='*50}")
        
        # Сохраняем файл с понятным именем!
        filename = f'experiment_results_{MY_TEAM}_{freeze_minute}.txt'
        with open(filename, 'w', encoding='utf-8') as file:
            file.write(f"=== ОТЧЕТ ИИ-АГЕНТА ПО ЗАМЕНАМ ({MY_TEAM}, {freeze_minute} МИНУТА) ===\n\n")
            
            for match_num in available_matches[:20]:
                print(f"Анализ матча №{match_num} (Минута {freeze_minute})...")
                try:
                    single_match_df = team_df[team_df['match_id'] == match_num].copy()
                    agent_answer, truth = run_agent_loop(single_match_df, freeze_minute, match_num, MY_TEAM)
                    
                    if agent_answer == "Нет данных":
                        continue
                        
                    file.write(f"МАТЧ №{match_num}\n")
                    file.write(f"🤖 Предложение ИИ ({freeze_minute} мин):\n{agent_answer}\n")
                    file.write(f"⚽ Реальные замены после {freeze_minute} мин:\n{truth}\n")
                    file.write("-" * 50 + "\n\n")
                    
                except Exception as e:
                    print(f"❌ Ошибка в матче {match_num}: {e}")

    print(f"\n✅ Сбор данных для команды {MY_TEAM} завершен!")