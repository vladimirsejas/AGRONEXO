"""Registro de procedência: todo dado diz de onde veio e quão confiável é."""

CONFIANCAS = ("alta", "media", "baixa")
MUNDOS = ("observado", "informado", "inferido")


def registrar_procedencia(fonte, data_coleta, responsavel, metodo, confianca, mundo):
    """Devolve um dicionário de procedência, depois de validar todos os campos."""
    campos = {
        "fonte": fonte,
        "data_coleta": data_coleta,
        "responsavel": responsavel,
        "metodo": metodo,
        "confianca": confianca,
        "mundo": mundo,
    }
    for nome, valor in campos.items():
        if valor is None or not str(valor).strip():
            raise ValueError("campo obrigatório vazio: %s" % nome)
    if confianca not in CONFIANCAS:
        raise ValueError("confianca deve ser um de %s" % (CONFIANCAS,))
    if mundo not in MUNDOS:
        raise ValueError("mundo deve ser um de %s" % (MUNDOS,))
    return dict(campos)
