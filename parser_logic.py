import re

def parse_meat_list(text: str):
    # Этот паттерн более гибкий:
    # 1. Ищет название до слова RM
    # 2. Берет число после RM (игнорируя /kg и пробелы)
    # 3. Ищет любые цифры внутри скобок ( )
    pattern = r"(?:^|\n)[-*]?\s*(.*?)\s*RM\s*(\d+).*?\((.*?)\)"
    
    matches = re.findall(pattern, text, re.IGNORECASE | re.DOTALL)
    results = []
    
    for name, price, weight_info in matches:
        # Убираем лишние переносы строк из названия
        clean_name = name.strip().replace('\n', ' ')
        
        # Вытаскиваем все цифры веса (например, "1.2-1.5" станет [1.2, 1.5])
        weights = re.findall(r"\d+\.\d+|\d+", weight_info)
        weights = [float(w) for w in weights]
        
        # Считаем средний вес (если 5кг, то 5.0, если 1.2-1.5, то 1.35)
        avg_w = sum(weights) / len(weights) if weights else 0
        
        results.append({
            "name": clean_name,
            "price": int(price),
            "avg_weight": round(avg_w, 2)
        })
    
    return results