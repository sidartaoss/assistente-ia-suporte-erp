import hashlib
import importlib
from pathlib import Path
import re
from threading import RLock

import suporte

trava = RLock()


def sincronizar():
    with trava:
        atual = hashlib.sha256(Path(suporte.__file__).read_bytes()).hexdigest()
        if suporte.CODIGO != atual:
            importlib.invalidate_caches()
            importlib.reload(suporte)
        if suporte.CODIGO != atual:
            raise RuntimeError("Reinicie o assistente para carregar a versão atual.")
        return suporte.REV, atual


def grupos(docs):
    agrupados = []
    for n, (linha, titulo, texto) in enumerate(docs, 1):
        if agrupados and agrupados[-1][-1][1] + 1 == linha and agrupados[-1][-1][2] == titulo:
            agrupados[-1].append((n, linha, titulo, texto))
        else:
            agrupados.append([(n, linha, titulo, texto)])
    return agrupados


def link(grupo):
    inicio, fim = grupo[0][1], grupo[-1][1]
    if inicio == fim:
        return f"linha {inicio}", f"#L{inicio}"
    return f"linhas {inicio}–{fim}", f"#L{inicio}-L{fim}"


def duracao(segundos):
    return f"{segundos:.2f} s".replace(".", ",") if segundos >= .01 else "< 0,01 s"


def nome_conversa(conversa):
    if not conversa:
        return "Nova conversa"
    nome = re.sub(r"[\[\]()*_~$!<>\\\x60]", "", conversa[0]["pergunta"])
    nome = nome[:39].strip() + ("…" if len(nome) > 39 else "")
    return f'{nome} · {conversa[-1]["hora"]} · {2*len(conversa)} mensagens'


CORES = {
    "Groq": ("#006849", "#def7ec"),
    "Limite atingido": ("#854409", "#fff0cf"),
    "IA local": ("#006849", "#def7ec"),
    "Documentação": ("#184d97", "#e8f1ff"),
    "Procedimento original": ("#184d97", "#e8f1ff"),
    "Trecho verificado": ("#623799", "#f1eaff"),
    "Esclarecer": ("#854409", "#fff0cf"),
    "Sem fonte": ("#445369", "#edf1f5"),
    "Indisponível": ("#9d3028", "#ffece9"),
}
