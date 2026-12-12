def load_and_sum(path: str) -> float:
    """Fayl o'qib, raqamlar yig'indisini qaytaradi. Ikkita funksiyaga bo'lib qayta yozing."""
    import ast
    with open(path) as f:
        numbers = ast.literal_eval(f.read())
    return sum(numbers)

def sum_rows(rows: list) -> float:
    """Faqat hisoblash — faylni o'qimaydi."""
    pass
