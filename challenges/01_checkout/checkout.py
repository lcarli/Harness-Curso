def calcular_total(itens, desconto_percentual):
    subtotal = sum(
        item["quantidade"] * float(item["preco"]) for item in itens
    )
    frete = 0 if subtotal >= 250 else 20
    desconto = subtotal * desconto_percentual / 100
    return round(subtotal - desconto + frete, 2)
