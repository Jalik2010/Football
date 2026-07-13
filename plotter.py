import matplotlib.pyplot as plt

def draw_timeline_plot():
    # Твои собранные данные
    minutes = [30, 45, 60, 75, 90]
    hit_rates = [85.0, 75.0, 55.0, 35.0, 0.0]
    recalls = [34.9, 32.8, 30.0, 29.6, 0.0]

    plt.figure(figsize=(10, 6))

    # Рисуем линии
    plt.plot(minutes, hit_rates, marker='o', linewidth=2.5, markersize=8, 
             label='Точность (Hit Rate)', color='#2196F3')
    plt.plot(minutes, recalls, marker='s', linewidth=2.5, markersize=8, 
             label='Полнота (Recall)', color='#FF9800')

    # Настраиваем график
    plt.title('Эффективность ИИ в зависимости от минуты "заморозки" матча', fontsize=14, pad=15)
    plt.xlabel('Минута матча', fontsize=12)
    plt.ylabel('Проценты (%)', fontsize=12)
    plt.xticks(minutes)
    plt.ylim(-5, 100)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(fontsize=12)

    # Добавляем подписи значений прямо на график
    for i in range(len(minutes)):
        plt.text(minutes[i], hit_rates[i] + 3, f"{hit_rates[i]}%", ha='center', color='#1565C0', fontweight='bold')
        plt.text(minutes[i], recalls[i] + 3, f"{recalls[i]}%", ha='center', color='#E65100', fontweight='bold')

    plt.tight_layout()
    plt.savefig('accuracy_by_minute.png', dpi=300)
    print("✅ График сохранен как 'accuracy_by_minute.png'")
    
    try:
        plt.show()
    except:
        pass

if __name__ == "__main__":
    draw_timeline_plot()