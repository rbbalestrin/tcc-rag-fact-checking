"""Gera as tabelas LaTeX da seção de resultados a partir das execuções.

Uso: python3 experimento/tabelas.py execucoes/teste_*.jsonl
Escreve artigo/Tabelas/resultados.tex, estratos.tex e confusao.tex.
Repetições do mesmo modelo (mesmo id sem o sufixo rN) viram média e desvio.
"""
import json, sys, os, collections, re
import numpy as np
import avaliar as A  # reaproveita métricas, bootstrap e McNemar

R = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(R, "..", "artigo", "Tabelas")
NOME_COND = {"com_rag": "Com RAG", "sem_rag": "Sem RAG", "irrelevante": "Evidência irrelevante"}
NOME_MOD = {"openai/gpt-5.6-luna": "GPT-5.6 Luna", "ollama:qwen3.5:9b-q4_K_M": "Qwen3.5 9B"}


def carregar(paths):
    """Agrupa por modelo e condição, mantendo cada repetição separada."""
    por_modelo = collections.defaultdict(lambda: collections.defaultdict(list))
    for p in paths:
        meta = json.load(open(p.replace(".jsonl", ".meta.json")))
        rep = int(re.search(r"_r(\d+)\.jsonl$", p).group(1))
        rows = [json.loads(l) for l in open(p)]
        for r in rows:
            por_modelo[meta["modelo"]][(r["condicao"], rep)].append(r)
    return por_modelo


def agregar(reps):
    """Média e desvio de acurácia e F1 macro entre repetições."""
    accs = [A.metricas(rs)["acuracia"] for rs in reps]
    f1s = [A.metricas(rs)["f1_macro"] for rs in reps]
    return (np.mean(accs), np.std(accs), np.mean(f1s), np.std(f1s))


def num(media, desvio, n_reps):
    return f"{media:.3f}" if n_reps == 1 else f"{media:.3f} $\\pm$ {desvio:.3f}"


def tabela_resultados(por_modelo):
    L = ["\\begin{table}[ht]", "\\centering",
         "\\caption{Desempenho por modelo e condição no conjunto de teste (250 alegações). "
         "O F1 por classe e os intervalos de 95\\%, estes por \\textit{bootstrap} de itens com "
         "2.000 reamostras, vêm da primeira repetição. O símbolo $\\pm$ indica o desvio entre repetições.}",
         "\\label{tab:resultados}", "\\small",
         "\\begin{tabular}{llrrrrr}", "\\toprule",
         "Modelo & Condição & Acurácia & IC 95\\% & F1 falso & F1 enganoso & F1 macro \\\\", "\\midrule"]
    for modelo, conds in por_modelo.items():
        condicoes = sorted({c for c, _ in conds}, key=lambda c: list(NOME_COND).index(c))
        for i, c in enumerate(condicoes):
            reps = [conds[(c, r)] for (cc, r) in sorted(conds) if cc == c]
            m1 = A.metricas(reps[0]); ic = A.bootstrap(reps[0])
            acc_m, acc_d, f1_m, f1_d = agregar(reps)
            nome_mod = NOME_MOD.get(modelo, modelo) if i == 0 else ""
            L.append(f"{nome_mod} & {NOME_COND[c]} & {num(acc_m, acc_d, len(reps))} & "
                     f"[{ic[0][0]:.3f}; {ic[0][1]:.3f}] & {m1['falso']['f1']:.3f} & "
                     f"{m1['enganoso']['f1']:.3f} & {num(f1_m, f1_d, len(reps))} \\\\")
        L.append("\\midrule")
    todos = next(iter(next(iter(por_modelo.values())).values()))
    maj = sum(r["rotulo"] == "falso" for r in todos) / len(todos)
    if L[-1] == "\\midrule":
        L.pop()
    L += ["\\midrule",
          f"\\multicolumn{{7}}{{l}}{{\\textit{{Baseline}} ``sempre falso'' neste conjunto: {maj:.3f}.}} \\\\",
          "\\bottomrule", "\\end{tabular}", "\\end{table}", ""]
    return "\n".join(L)


def tabela_estratos(por_modelo):
    L = ["\\begin{table}[ht]", "\\centering",
         "\\caption{Acurácia por estrato, primeira repetição de cada condição.}",
         "\\label{tab:estratos}", "\\small", "\\begin{tabular}{llrrrr}", "\\toprule",
         "Modelo & Estrato & $n$ & Com RAG & Sem RAG & Evid. sorteada \\\\", "\\midrule"]
    filtros = [
        ("Publicada após o corte de conhecimento", lambda r: r["data_item"] >= A.CORTE_CONHECIMENTO),
        ("Publicada antes do corte", lambda r: r["data_item"] < A.CORTE_CONHECIMENTO),
        ("Com checagem anterior relacionada", lambda r: (r["sim_top"] or [0])[0] >= A.LIMIAR_RELACIONADA),
        ("Sem checagem anterior relacionada", lambda r: (r["sim_top"] or [0])[0] < A.LIMIAR_RELACIONADA),
        ("Alegação composta", lambda r: r["composta"]),
        ("Alegação simples", lambda r: not r["composta"]),
    ]
    for modelo, conds in por_modelo.items():
        for i, (nome, fn) in enumerate(filtros):
            cel = []
            for c in ("com_rag", "sem_rag", "irrelevante"):
                rs = [r for r in conds.get((c, 1), []) if fn(r)]
                cel.append(f"{A.metricas(rs)['acuracia']:.3f}" if rs else "--")
            n = len([r for r in conds.get(("com_rag", 1), []) if fn(r)])
            L.append(f"{NOME_MOD.get(modelo, modelo) if i == 0 else ''} & {nome} & {n} & " + " & ".join(cel) + " \\\\")
        L.append("\\midrule")
    if L[-1] == "\\midrule":
        L[-1] = "\\bottomrule"
    L += ["\\end{tabular}", "\\end{table}", ""]
    return "\n".join(L)


def tabela_confusao(por_modelo):
    L = ["\\begin{table}[ht]", "\\centering",
         "\\caption{Matriz de confusão por modelo e condição, primeira repetição. "
         "Cada célula conta itens cujo rótulo de referência é o da linha e cujo veredito é o da coluna.}",
         "\\label{tab:confusao}", "\\small", "\\begin{tabular}{llrrrr}", "\\toprule",
         "\\multicolumn{2}{l}{} & \\multicolumn{2}{c}{Referência falso} & \\multicolumn{2}{c}{Referência enganoso} \\\\",
         "\\cmidrule(lr){3-4} \\cmidrule(lr){5-6}",
         "Modelo & Condição & falso & enganoso & falso & enganoso \\\\", "\\midrule"]
    for modelo, conds in por_modelo.items():
        condicoes = sorted({c for c, _ in conds}, key=lambda c: list(NOME_COND).index(c))
        for i, c in enumerate(condicoes):
            m = A.metricas(conds[(c, 1)])["confusao"]
            nome = NOME_MOD.get(modelo, modelo) if i == 0 else ""
            L.append(f"{nome} & {NOME_COND[c]} & {m['falso->falso']} & {m['falso->enganoso']} & "
                     f"{m['enganoso->falso']} & {m['enganoso->enganoso']} \\\\")
        L.append("\\midrule")
    if L[-1] == "\\midrule":
        L[-1] = "\\bottomrule"
    L += ["\\end{tabular}", "\\end{table}", ""]
    return "\n".join(L)


def tabela_custo(por_modelo):
    L = ["\\begin{table}[ht]", "\\centering",
         "\\caption{Custo, consumo de \\textit{tokens} e latência de uma execução completa do conjunto de teste, "
         "com as três condições sobre os 250 itens. Medido na primeira repetição.}",
         "\\label{tab:custo}", "\\small", "\\begin{tabular}{lrrrrr}", "\\toprule",
         "Modelo & Respostas & Entrada & Saída & Latência & Custo por item \\\\",
         " & & (\\textit{tokens}) & (\\textit{tokens}) & (s) & (US\\$) \\\\", "\\midrule"]
    for modelo, conds in por_modelo.items():
        rs = [r for (c, rep), v in conds.items() if rep == 1 for r in v]
        custo = sum(r["custo_usd"] or 0 for r in rs)
        ent = np.mean([r["prompt_tokens"] for r in rs if r["prompt_tokens"]])
        sai = np.mean([r["out_tokens"] for r in rs if r["out_tokens"]])
        custo_txt = "sem custo por chamada" if custo == 0 else f"{custo/250:.5f}"
        L.append(f"{NOME_MOD.get(modelo, modelo)} & {len(rs)} & {ent:.0f} & {sai:.0f} & "
                 f"{np.mean([r['latencia_s'] for r in rs]):.1f} & {custo_txt} \\\\")
    L += ["\\bottomrule", "\\end{tabular}", "\\end{table}", ""]
    return "\n".join(L)


def mcnemar_txt(por_modelo):
    L = []
    for modelo, conds in por_modelo.items():
        for outra in ("sem_rag", "irrelevante"):
            a, b = conds.get(("com_rag", 1)), conds.get((outra, 1))
            if a and b:
                L.append(f"{NOME_MOD.get(modelo, modelo)} com RAG vs {NOME_COND[outra]}: {A.mcnemar(a, b)}")
    return "\n".join(L)


if __name__ == "__main__":
    por_modelo = carregar(sys.argv[1:])
    os.makedirs(SAIDA, exist_ok=True)
    for nome, conteudo in [("resultados", tabela_resultados(por_modelo)),
                           ("estratos", tabela_estratos(por_modelo)),
                           ("custo", tabela_custo(por_modelo)),
                           ("confusao", tabela_confusao(por_modelo))]:
        open(os.path.join(SAIDA, nome + ".tex"), "w").write(conteudo)
        print("escrito", os.path.join("artigo/Tabelas", nome + ".tex"))
    print("\nMcNemar (para o texto da seção):")
    print(mcnemar_txt(por_modelo))
