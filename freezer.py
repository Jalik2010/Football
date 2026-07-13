import pandas as pd

def freeze_match_for_llm(df, freeze_minute, match_id=None):
    match_df = df[df['match_id'] == match_id].copy() if match_id is not None else df.copy()
    
    frozen_df = match_df[match_df['minute'] <= freeze_minute].copy()
    frozen_df = frozen_df.dropna(subset=['event_player_name'])
    
    # Агрегация действий
    stats = pd.crosstab(frozen_df['event_player_name'], frozen_df['type_name'])
    
    # xG и Команды
    if 'event_shot_xg' in frozen_df.columns:
        xg_sum = frozen_df.groupby('event_player_name')['event_shot_xg'].sum().rename('Total_xG')
    else:
        xg_sum = pd.Series(0, index=stats.index, name='Total_xG')
        
    teams = frozen_df.groupby('event_player_name')['team_name'].first()
        
    # Соединяем
    player_profiles = stats.join(xg_sum).join(teams).reset_index()
    
    # --- ВСТАВЛЯЕМ СЮДА: Сортировка и выбор Топ-15 ---
    # Вычисляем общую активность игрока (сумма всех колонок с событиями)
    # Исключаем колонки с именами и xG, чтобы считать только действия
    cols_to_sum = stats.columns
    player_profiles['impact'] = player_profiles[cols_to_sum].sum(axis=1)
    
    # Сортируем по убыванию активности и берем первые 15
    player_profiles = player_profiles.sort_values(by='impact', ascending=False).head(15)
    
    # Удаляем вспомогательную колонку
    player_profiles = player_profiles.drop(columns=['impact'])
    # ------------------------------------------------
    
    # Ключевые события для LLM
    important_events = [
        'Pass', 'Shot', 'Duel', 'Interception', 'Clearance', 
        'Foul Committed', 'Foul Won', 'Ball Recovery', 'Pressure', 'Dribble'
    ]
    
    cols_to_keep = ['event_player_name', 'team_name', 'Total_xG']
    for event in important_events:
        if event in player_profiles.columns:
            cols_to_keep.append(event)
            
    return player_profiles[cols_to_keep]