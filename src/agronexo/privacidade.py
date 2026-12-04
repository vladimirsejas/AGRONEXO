"""Proteção de grupos pequenos: com poucos produtores, uma linha identifica uma pessoa."""


def suprimir_grupos_pequenos(linhas, campo_grupo, campo_produtor, minimo=3):
    """Oculta os valores numéricos de grupos com menos de `minimo` produtores distintos.

    `linhas` é uma lista de dicionários e não é alterada. Cada linha devolvida
    ganha o campo "suprimido" (True ou False). Nas linhas suprimidas, todos os
    campos numéricos (int ou float, exceto bool) viram None.
    """
    produtores = {}
    for linha in linhas:
        produtores.setdefault(linha[campo_grupo], set()).add(linha[campo_produtor])
    resultado = []
    for linha in linhas:
        nova = dict(linha)
        suprimir = len(produtores[linha[campo_grupo]]) < minimo
        if suprimir:
            for chave, valor in nova.items():
                if isinstance(valor, (int, float)) and not isinstance(valor, bool):
                    nova[chave] = None
        nova["suprimido"] = suprimir
        resultado.append(nova)
    return resultado
