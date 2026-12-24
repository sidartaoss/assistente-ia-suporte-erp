import os
import nuvem
from datetime import datetime
from time import perf_counter

import streamlit as st

import suporte
from interface import CORES, duracao, grupos, link, nome_conversa, sincronizar

st.set_page_config(page_title="Suporte • ERP Delphi", page_icon="📘")
st.html(suporte.ROOT / "estilo.css")
assinatura = sincronizar()


def config(nome):
    try:
        return str(st.secrets.get(nome, os.getenv(nome, ""))).strip()
    except FileNotFoundError:
        return os.getenv(nome, "").strip()


cloud = config("ERP_AMBIENTE").lower() == "cloud"
chave = config("GROQ_API_KEY") if cloud else ""


@st.cache_resource(max_entries=1)
def carregar(versao, cloud):
    busca = suporte.Busca(cloud=cloud)
    if busca.assinatura != versao:
        raise RuntimeError("A base mudou. Atualize a página.")
    return busca


def exibir(item):
    with st.chat_message("user", avatar=":material/person:"):
        st.text(item["pergunta"])
    with st.chat_message("assistant", avatar=":material/menu_book:"):
        modo = item["modo"]
        cor, fundo = CORES[modo]
        rotulo = {"Trecho verificado":"Fonte consultada", "Esclarecer":"Esclarecimento",
                  "Sem fonte":"Sem evidência", "Indisponível":"IA indisponível"}.get(modo, modo)
        st.html(f'<div class="meta"><b style="background:{fundo};color:{cor}">{rotulo}</b>'
                f'<span>{item["hora"]} &nbsp; · &nbsp; {duracao(item["segundos"])}</span></div>')
        if item.get("versao") != assinatura:
            st.caption("Resposta anterior à atualização da base. Refaça a pergunta para atualizar.")
        if modo == "Indisponível":
            st.warning("IA indisponível. Veja o texto original do manual.")
        if modo == "Limite atingido":
            st.warning("Limite de consultas com IA atingido. Exibindo o manual.")
        if modo == "Trecho verificado":
            st.caption("Para preservar a precisão da resposta, apresentamos o procedimento original da documentação.")
        docs = item["docs"]
        if not docs:
            st.info(item["texto"])
            return
        if modo in ("IA local", "Groq"):
            st.text(item["texto"])
        else:
            for n, (_, _, texto) in enumerate(docs, 1):
                if len(docs) > 1:
                    st.markdown(f"**Passo {n}**")
                st.text(suporte.limpar(texto))
        fontes = grupos(docs)
        with st.expander(f"Conferir fontes ({len(fontes)})"):
            for grupo in fontes:
                if grupo[0][1] == 0:
                    st.caption(f"Guia da Demo v2.10.1 · {grupo[0][2]}")
                    continue
                linhas, ancora = link(grupo)
                ids = " ".join(f"[{d[0]}]" for d in grupo) if modo in ("IA local", "Groq") else ""
                st.markdown(f"**{ids} {grupo[0][2]}** · [{linhas} ↗]({suporte.URL}{ancora})")
                if modo in ("IA local", "Groq"):
                    for _, _, _, t in grupo:
                        st.text(suporte.limpar(t))


estado = st.session_state
if "conversas" not in estado:
    estado.conversas = [[]]
    estado.ativa = 0

with st.sidebar:
    st.subheader("Suporte ERP Delphi")
    if cloud:
        if "limite" not in estado:
            estado.limite = nuvem.Limite(3, 20)
        st.caption("A pergunta é processada na nuvem. Ao ativar a IA, você permite enviar a pergunta atual e trechos do manual à Groq. Evite dados pessoais ou confidenciais.")
        gerar = st.toggle("Usar IA da Groq", value=False, disabled=not chave) and bool(chave)
        status = "Groq configurada" if chave else "Somente manual"
        detalhe = "GPT-OSS 20B · Groq" if gerar else "Consulta documental"
        if carregar(assinatura, cloud).db is None:
            st.warning("Modelo de busca indisponível. Busca por palavras com BM25.")
    else:
        gerar = st.toggle("Respostas com IA local", value=True)
        status = suporte.situacao_ollama()
        detalhe = "Qwen3 1.7B · ChromaDB + BM25<br>Processamento local"
    cor = "#007354" if status in ("Ollama conectado", "Groq configurada") else "#944314"
    st.html(f'<div class="ambiente"><strong style="color:{cor}">● {status}</strong>'
            f'{detalhe}<br>'
            f'Assistente v{suporte.VERSAO} · ERP v2.10.0<br>Índice {assinatura[1][:8]}</div>')
    a, b = (st, None) if cloud else st.columns(2)
    a.link_button("Manual ↗", suporte.URL, width="stretch")
    with st.expander("Guia da Demo v2.10.1"):
        for assunto, _, texto in suporte.GUIA_DEMO:
            st.markdown(f"**{assunto}** — {texto}")
    if not cloud and b.button("Atualizar", help="Recriar o índice e verificar o Ollama", width="stretch"):
        carregar.clear()
        with st.spinner("Recriando índice…"):
            carregar(assinatura, cloud)
        st.toast("Índice atualizado")
    if st.button("Nova conversa", icon=":material/add:", type="primary", width="stretch"):
        if estado.conversas[estado.ativa]:
            if [] not in estado.conversas:
                estado.conversas.append([])
            estado.ativa = estado.conversas.index([])
    st.subheader("Histórico da sessão")
    for i in reversed(range(len(estado.conversas))):
        conversa = estado.conversas[i]
        nome = nome_conversa(conversa)
        if st.button(nome, key=f"chat{i}",
                     disabled=i == estado.ativa, width="stretch"):
            estado.ativa = i
            st.rerun()
    st.caption("Histórico temporário. Recarregar a página pode apagá-lo.")
    if st.button("Limpar histórico", icon=":material/delete_outline:"):
        estado.confirmar = True
    if estado.get("confirmar"):
        st.warning("Apagar todas as conversas desta sessão?")
        if st.button("Apagar conversas", key="apagar"):
            estado.conversas, estado.ativa, estado.confirmar = [[]], 0, False
            st.rerun()
        if st.button("Manter conversas"):
            estado.confirmar = False
            st.rerun()

historico = estado.conversas[estado.ativa]
if historico:
    st.html('<div class="hero compact"><small>ERP DELPHI &nbsp; / &nbsp; CENTRAL DE AJUDA</small></div>')
else:
    st.html("""<div class="hero"><small>ERP DELPHI &nbsp; / &nbsp; CENTRAL DE AJUDA</small>
<h1>Como posso ajudar?</h1>
<p>Consulte o manual de cadastros, vendas, financeiro e NF-e.</p></div>""")

pergunta = None
if not historico:
    st.caption("PERGUNTAS FREQUENTES")
    exemplos = ["Como estornar uma baixa?", "Como gerar contas a receber pelo pedido?",
                "Como consultar rejeições de NF-e?"]
    for i, (col, exemplo) in enumerate(zip(st.columns(3), exemplos)):
        if col.button(exemplo, key=f"ex{i}", width="stretch"):
            pergunta = exemplo
for item in historico:
    exibir(item)

st.caption("Cada pergunta é independente. Informe o módulo e evite dados pessoais.")
entrada = st.chat_input("Ex. Como informar uma baixa parcial?", max_chars=400)
pergunta = (entrada or pergunta or "").strip()
if pergunta:
    with st.chat_message("user", avatar=":material/person:"):
        st.text(pergunta)
    inicio = perf_counter()
    with st.spinner("Consultando o manual e preparando a resposta…", show_time=True):
        resultado = suporte.responder(carregar(assinatura, cloud), pergunta, gerar,
                                     cloud=cloud, chave=chave, sessao=estado.get("limite"))
    historico.append(dict(**resultado, versao=assinatura, pergunta=pergunta, hora=datetime.now().strftime("%H:%M"),
                         segundos=perf_counter()-inicio))
    st.rerun()
