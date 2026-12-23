"""Avaliação explícita com a API real. Usa apenas casos públicos e o manual."""
from collections import Counter
import csv
import json
import os
from time import monotonic, perf_counter, sleep
import tomllib

import nuvem
from suporte import Busca, ROOT, responder, VERSAO


def ausentes(termos, texto):
    texto = " ".join(texto.casefold().split())
    if "data final em branco" in texto:
        texto = texto.replace("data final em branco", "data final vazia")
    return [t for t in termos.split("|") if t and t.casefold() not in texto]


def avaliar():
    arquivo = ROOT / ".streamlit/secrets.toml"
    chave = os.getenv("GROQ_API_KEY", "")
    if arquivo.exists():
        with arquivo.open("rb") as f:
            chave = tomllib.load(f).get("GROQ_API_KEY", chave)
    if not chave:
        raise SystemExit("Configure GROQ_API_KEY.")
    with (ROOT / "casos.csv").open(encoding="utf8") as f:
        casos = list(csv.DictReader(f, delimiter=";"))
    if len(casos) != 40 or len({c["pergunta"] for c in casos}) != 40:
        raise ValueError("Matriz inválida")
    busca = Busca(cloud=True)
    if busca.db is None:
        raise SystemExit("Busca vetorial indisponível")
    resultados = []
    sessao = nuvem.Limite()
    for i, c in enumerate(casos, 1):
        if len(sessao.fila) >= sessao.minuto:
            espera = sessao.fila[-sessao.minuto] + 61 - monotonic()
            if espera > 0:
                sleep(espera)
        inicio = perf_counter()
        r = responder(busca, c["pergunta"], True, cloud=True, chave=chave, sessao=sessao)
        linhas = [str(d[0]) for d in r.pop("docs")]
        esperado = set(filter(None, c["linhas"].split(",")))
        faltam = ausentes(c["termos"], r["texto"])
        ok = (esperado.issubset(linhas) and not faltam and r["modo"] in
              ("Groq", "Procedimento original", "Trecho verificado")) if esperado else (
              not linhas and r["modo"] == ("Esclarecer" if c["area"] == "Ambígua" else "Sem fonte"))
        item = dict(**c, **r, fontes=linhas, faltam=faltam, ok=ok, segundos=round(perf_counter()-inicio, 3))
        resultados.append(item)
        print(i, r["modo"], r.get("motivo", ""), faltam, ok, flush=True)
    (ROOT / "resultados_groq.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False)+"\n"
        for x in resultados), encoding="utf8")
    relatorio(resultados)
    return all(r["ok"] for r in resultados)


def relatorio(resultados):
    contagem = Counter(r["modo"] for r in resultados)
    tabela = [f"# Avaliação Groq v{VERSAO}", "", f"Modelo {nuvem.MODELO}. Busca híbrida E5 e BM25.",
              "", f"**{sum(r['ok'] for r in resultados)}/40** casos atenderam aos critérios automáticos.",
              "", "A aprovação verifica fontes esperadas, termos e tratamento de dúvidas sem base. "
              "Inclui respostas documentais. A verificação lexical não garante correção semântica.",
              "", *[f"- {k} — {v}" for k,v in contagem.items()], "",
              "Na vigência, a expressão ‘data final em branco’ equivale a ‘data final vazia’.", "",
              "[Respostas e tempos](resultados_groq.jsonl)", "",
              "| Pergunta | Origem | Critérios | Motivo da substituição ou termos ausentes |",
              "|---|---|---|---|"]
    for r in resultados:
        motivo = r.get("motivo") or ", ".join(r["faltam"])
        tabela.append(f"| {r['pergunta']} | {r['modo']} | {'OK' if r['ok'] else 'Revisar'} | {motivo} |")
    (ROOT / "AVALIACAO_GROQ.md").write_text("\n".join(tabela)+"\n", encoding="utf8")
    print(contagem)


if __name__ == "__main__":
    raise SystemExit(0 if avaliar() else 1)
