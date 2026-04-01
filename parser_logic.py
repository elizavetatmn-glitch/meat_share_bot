import re

def parse_meat_list(text: str):
    # Регулярка теперь более гибкая:
    # 1. Название может быть в начале строки или после переноса
    # 2. Ищем число после RM
    # 3. Вес в скобках опционален
    pattern = r"(?:^|\n)[-*]?\s*(.*?)\s*RM\s*(\d+)(?:.*?\((\d+\.?\d*(?:-\d+\.?\d*)?)\s*[kк][gг]?\))?"
    
    matches = re.finditer(pattern, text, re.IGNORECASE | re.DOTALL)
    results = []
    
    for match in matches:
        name = match.group(1).strip().replace('\n', ' ')
        price = match.group(2)
        weight_info = match.group(3) if match.group(3) else ""
        
        # Вытаскиваем все числа для веса
        weights = re.findall(r"\d+\.\d+|\d+", weight_info)
        weights = [float(w) for w in weights]
        
        # Считаем средний вес
        avg_w = sum(weights) / len(weights) if weights else 0
        
        results.append({
            "name": name,
            "price": int(price),
            "avg_weight": round(avg_w, 2)
        })
    
    return results