import csv
import json
import sys
from time import perf_counter
from suporte import Busca, ROOT


def avaliar():
    busca = Busca()
    with (ROOT / "casos.csv").open(encoding="utf8") as arq:
        casos = list(csv.DictReader(arq, delimiter=";"))
    assert len(set(c["pergunta"] for c in casos)) == 40
    if "--busca" in sys.argv:
        for c in casos:
            print(c["linhas"], [d[0] for d in busca.consultar(c["pergunta"])], c["pergunta"])
        return
    from suporte import responder
    destino = ROOT / "resultados.jsonl"
    parcial = destino.with_suffix(".tmp")
    with parcial.open("w", encoding="utf8") as saida:
        for c in casos:
            inicio = perf_counter()
            r = responder(busca, c["pergunta"], True)
            esperado = set(map(int, filter(None, c["linhas"].split(","))))
            linhas = [d[0] for d in r.pop("docs")]
            recuperou = esperado.issubset(linhas) if esperado else not linhas
            faltam = [t for t in c["termos"].split("|") if t and t.lower() not in r["texto"].lower()]
            ok = recuperou and not faltam and r["modo"] != "Indisponível"
            if not esperado:
                ok = ok and r["modo"] == ("Esclarecer" if c["area"] == "Ambígua" else "Sem fonte")
            item = dict(**c, **r, fontes=linhas, recuperou=recuperou, faltam=faltam,
                        ok=ok, segundos=round(perf_counter()-inicio, 2))
            print(json.dumps(item, ensure_ascii=False), file=saida, flush=True)
    parcial.replace(destino)
    relatorio()


def relatorio():
    from collections import Counter
    from statistics import median
    resultados = [json.loads(l) for l in (ROOT / "resultados.jsonl").read_text(encoding="utf8").splitlines()]
    tempos = [r["segundos"] for r in resultados if r["modo"] == "IA local"]
    print("Critérios atendidos", sum(r["ok"] for r in resultados), "/", len(resultados))
    print(Counter(r["modo"] for r in resultados))
    if tempos:
        print("Mediana de síntese em segundos", median(tempos))
    total = sum(r["ok"] for r in resultados)
    linhas = ["# Avaliação do assistente de suporte", "",
              f"**{total} de {len(resultados)} casos atenderam aos critérios automáticos.**", "",
              "Base ERP v2.10.0 · Qwen3 1.7B local · índice previamente carregado", "",
              "Os casos orientaram os ajustes da busca. Esta é uma avaliação de regressão, sem conjunto independente. "
              "Verificamos as linhas esperadas e a presença de termos essenciais ou a recusa e o pedido de esclarecimento. "
              "O resultado inclui transcrições do manual e não mede sozinho a correção semântica da IA.", ""]
    for modo, n in Counter(r["modo"] for r in resultados).items():
        linhas.append(f"- {modo} — {n}")
    if tempos:
        linhas.extend(["", f"Mediana das respostas exibidas como IA local — {median(tempos):.2f} s"])
    linhas.extend(["", "| Área | Pergunta | Linhas | Resposta | Tempo | Resultado |",
                   "|---|---|---|---|---:|---|"])
    for r in resultados:
        fontes = ", ".join(map(str, r["fontes"])) or "—"
        status = "OK" if r["ok"] else "Revisar"
        linhas.append(f'| {r["area"]} | {r["pergunta"]} | {fontes} | {r["modo"]} | {r["segundos"]:.2f} s | {status} |')
    (ROOT / "AVALIACAO.md").write_text("\n".join(linhas) + "\n", encoding="utf8")
    for r in resultados:
        if not r["ok"]:
            print("Revisar", r["pergunta"], r["fontes"], r["faltam"])


if __name__ == "__main__":
    relatorio() if "--relatorio" in sys.argv else avaliar()
