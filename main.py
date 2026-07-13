import pandas as pd
import time
from freezer import freeze_match_for_llm
import brain_requests as brain

def get_actual_substitutions(match_df, freeze_minute):
    """Ищем замены, которые произошли в реальности после момента заморозки."""
    future_df = match_df[match_df['minute'] > freeze_minute]
    subs = future_df[future_df['type_name'] == 'Substitution']
    
    if subs.empty:
        return "Тренер никого не заменил."
        
    sub_list = []
    for _, row in subs.iterrows():
        player_out = row['event_player_name']
        min_sub = row['minute']
        sub_list.append(f"{player_out} (на {min_sub}-й мин.)")
        
    return ", ".join(sub_list)

def run_agent_loop(match_df, freeze_minute, match_num, my_team):
    print(f"--- Заморозка матча №{match_num} на {freeze_minute}-й минуте ---")
    frozen_snapshot_df = freeze_match_for_llm(match_df, freeze_minute)
    context_text = frozen_snapshot_df.to_markdown(index=False)
    
    prompt = f"""
    Ты — футбольный аналитик. 
    Матч остановлен на {freeze_minute}-й минуте. Данные команды '{my_team}':

    {context_text}

    Кого тренер должен заменить прямо сейчас из-за неэффективности?
    ВНИМАНИЕ: ОТВЕЧАЙ КРАТКО! МАКСИМУМ 3 ПРЕДЛОЖЕНИЯ.
    """
    
    print("--- Отправка запроса в LLM... ---")
    answer = brain.ask(prompt)
    actual_subs = get_actual_substitutions(match_df, freeze_minute)
    
    return answer, actual_subs


if __name__ == "__main__":
    FILE_PATH = 'La_liga_2019_20_events.csv' 
    
    print("📥 Загрузка данных (это займет пару секунд)...")
    df = pd.read_csv(FILE_PATH, low_memory=False)
    
    print("🔍 Парсинг матчей...")
    # Идеальный парсер
    df['is_new_match'] = (df['period'] == 1) & (df['period'].shift(1) != 1)
    df.loc[0, 'is_new_match'] = True 
    df['match_id'] = df['is_new_match'].cumsum()
    
    # ==========================================
    # 1. ИНТЕРАКТИВНЫЙ ВЫБОР КОМАНДЫ
    # ==========================================
    teams = sorted(df['team_name'].dropna().unique())
    print("\n🏆 СПИСОК ДОСТУПНЫХ КОМАНД:")
    for i, team in enumerate(teams, 1):
        print(f"{i}. {team}")
        
    while True:
        try:
            team_input = input("\n👉 Введите номер команды (например, 3): ")
            team_idx = int(team_input) - 1
            if 0 <= team_idx < len(teams):
                MY_TEAM = teams[team_idx]
                break
            else:
                print("❌ Команды с таким номером нет. Попробуйте еще раз.")
        except ValueError:
            print("❌ Пожалуйста, введите числовое значение.")

    print(f"\n✅ Вы выбрали команду: {MY_TEAM}")
    
    # Оставляем только нужную команду
    team_df = df[df['team_name'] == MY_TEAM].copy()
    available_matches = team_df['match_id'].unique()
    
    # ==========================================
    # 2. ИНТЕРАКТИВНЫЙ ВЫБОР МАТЧА
    # ==========================================
    print(f"\n📋 ДОСТУПНЫЕ МАТЧИ ДЛЯ '{MY_TEAM}' (Всего: {len(available_matches)}):")
    for m_id in available_matches:
        events_count = len(team_df[team_df['match_id'] == m_id])
        
        # Находим соперника (все команды в этом матче, кроме выбранной)
        match_teams = df[df['match_id'] == m_id]['team_name'].unique()
        opponents = [t for t in match_teams if t != MY_TEAM]
        opponent_str = opponents[0] if opponents else "Неизвестно"
        
        print(f"  [{m_id}] Против: {opponent_str} (Событий: {events_count})")
        
    while True:
        try:
            match_input = input(f"\n👉 Введите номер матча из квадратных скобок (например, {available_matches[0]}): ")
            SELECTED_MATCH = int(match_input)
            if SELECTED_MATCH in available_matches:
                break
            else:
                print("❌ Такого матча нет в списке. Попробуйте еще раз.")
        except ValueError:
            print("❌ Пожалуйста, введите числовое значение.")

    # ==========================================
    # 3. ИНТЕРАКТИВНЫЙ ВЫБОР МИНУТЫ
    # ==========================================
    while True:
        minute_input = input("\n⏱ Введите минуту для 'заморозки' матча (от 1 до 90, нажми Enter для 60 по умолчанию): ")
        
        # Если пользователь просто нажал Enter
        if minute_input.strip() == "":
            FREEZE_MINUTE = 60
            break
        # Если ввел число
        elif minute_input.strip().isdigit():
            FREEZE_MINUTE = int(minute_input.strip())
            if 1 <= FREEZE_MINUTE <= 120: # 120 на случай овертаймов
                break
            else:
                print("❌ Пожалуйста, введите реальную минуту матча (от 1 до 120).")
        else:
            print("❌ Пожалуйста, введите числовое значение.")

    print(f"\n❄️ Отлично! ИИ получит данные только с 1-й по {FREEZE_MINUTE}-ю минуту.")

    # ==========================================
    # ЗАПУСК АНАЛИЗА
    # ==========================================
    print(f"\n🚀 ЗАПУСК АНАЛИЗА ДЛЯ МАТЧА №{SELECTED_MATCH} 🚀")
    
    try:
        # Отрезаем кусок данных только для текущего матча
        single_match_df = team_df[team_df['match_id'] == SELECTED_MATCH].copy()
        
        # Передаем этот кусок агенту
        agent_answer, truth = run_agent_loop(single_match_df, FREEZE_MINUTE, SELECTED_MATCH, MY_TEAM)
        
        print("\n==================================================")
        print(f"🤖 МНЕНИЕ ИИ-АГЕНТА (на {FREEZE_MINUTE}-й минуте):")
        print("==================================================")
        print(agent_answer)
        
        print("\n==================================================")
        print(f"⚽ РЕАЛЬНОСТЬ (Кого на самом деле заменил тренер после {FREEZE_MINUTE}-й мин):")
        print("==================================================")
        print(f"Реальные замены: {truth}")
        print("==================================================\n")
        
    except Exception as e:
        print(f"\n❌ Ошибка во время анализа матча: {e}")