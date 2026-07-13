import re
import os

def parse_real_subs(real_text):
    if "Тренер никого не заменил" in real_text:
        return []
    clean_text = re.sub(r'\(на \d+-й мин\.\)', '', real_text)
    subs = [name.strip() for name in clean_text.split(',') if name.strip()]
    return subs

def check_match(ai_text, real_subs):
    hits = []
    ai_text_lower = ai_text.lower()
    for sub in real_subs:
        name_parts = sub.lower().split()
        for part in name_parts:
            if len(part) >= 4 and part in ai_text_lower:
                hits.append(sub)
                break
    return hits

def run_grader():
    print("📊 АВТОМАТИЧЕСКАЯ ОЦЕНКА РЕЗУЛЬТАТОВ (GRADER)")
    my_team = input("👉 Введите точное название команды (например, Barcelona): ").strip()
    user_input = input("⏱ Введите минуты через запятую (например, 45, 60, 75): ")
    
    minutes = []
    for m in user_input.split(','):
        if m.strip().isdigit():
            minutes.append(int(m.strip()))
            
    print(f"\n{'='*50}\n🏆 РЕЗУЛЬТАТЫ ДЛЯ КОМАНДЫ '{my_team}'\n{'='*50}")
    
    for minute in minutes:
        # Ищем файл с правильным названием
        filepath = f'experiment_results_{my_team}_{minute}.txt'
        
        if not os.path.exists(filepath):
            print(f"❌ Файл {filepath} не найден. Пропускаем...")
            continue
            
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        blocks = content.split('МАТЧ №')[1:]
        total_matches = len(blocks)
        matches_with_hits = 0
        total_actual_subs = 0
        total_ai_hits = 0

        for block in blocks:
            lines = block.strip().split('\n')
            ai_text = ""
            real_text = ""
            mode = None
            for line in lines:
                if "🤖 Предложение ИИ" in line:
                    mode = "AI"
                    continue
                elif "⚽ Реальные замены" in line:
                    mode = "REAL"
                    continue
                elif "----" in line:
                    continue
                    
                if mode == "AI":
                    ai_text += line + " "
                elif mode == "REAL":
                    real_text += line + " "

            real_subs = parse_real_subs(real_text)
            hits = check_match(ai_text, real_subs)
            
            total_actual_subs += len(real_subs)
            total_ai_hits += len(hits)
            
            if hits:
                matches_with_hits += 1

        print(f"⏱ Итоги для {minute}-й минуты:")
        if total_matches > 0:
            match_accuracy = (matches_with_hits / total_matches) * 100
            print(f"   🎯 Точность (Hit Rate): {match_accuracy:.1f}%")
        if total_actual_subs > 0:
            recall = (total_ai_hits / total_actual_subs) * 100
            print(f"   🔍 Полнота (Recall): {recall:.1f}%\n")

if __name__ == "__main__":
    run_grader()