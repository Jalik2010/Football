import pandas as pd
from freezer import freeze_match_for_llm

def get_actual_substitutions(match_df, freeze_minute):
    future_df = match_df[match_df['minute'] > freeze_minute]
    subs = future_df[future_df['type_name'] == 'Substitution']
    return [row['event_player_name'] for _, row in subs.iterrows()]

def run_baseline():
    FILE_PATH = 'La_liga_2019_20_events.csv' 
    
    print("📥 Загрузка данных для Бейзлайна...")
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
    available_matches = team_df['match_id'].unique()[:20]
    
    print(f"\n🤖 ИТОГИ ГЛУПОГО АГЕНТА (БЕЙЗЛАЙН - {MY_TEAM}):")
    
    for freeze_minute in MINUTES_TO_TEST:
        matches_with_hits = 0
        total_actual_subs = 0
        total_baseline_hits = 0
        valid_matches = 0
        
        for match_num in available_matches:
            single_match_df = team_df[team_df['match_id'] == match_num].copy()
            frozen_df = freeze_match_for_llm(single_match_df, freeze_minute)
            if frozen_df.empty:
                continue
                
            valid_matches += 1
            baseline_guesses = frozen_df['event_player_name'].tail(3).tolist()
            actual_subs = get_actual_substitutions(single_match_df, freeze_minute)
            hits = [player for player in baseline_guesses if player in actual_subs]
            
            total_actual_subs += len(actual_subs)
            total_baseline_hits += len(hits)
            if hits:
                matches_with_hits += 1
                
        if valid_matches > 0:
            hit_rate = (matches_with_hits / valid_matches) * 100
            print(f"[{freeze_minute}-я минута] Точность (Hit Rate): {hit_rate:.1f}% | Recall: {(total_baseline_hits / total_actual_subs) * 100 if total_actual_subs > 0 else 0:.1f}%")

if __name__ == "__main__":
    run_baseline()