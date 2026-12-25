def format_number(value: int):
    if value >= 1000:
        number = value / 1000
    return f"{number:.0f}K"
