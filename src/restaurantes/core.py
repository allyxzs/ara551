"""Núcleo do ARA 551 Restaurantes & Bares — cardápio, mesas, delivery e salão.

100% local e offline, só biblioteca padrão. Os dados são dicionários simples
(JSON): cardápio com preço/custo/vendas, mesas do salão, pedidos de delivery
e escala da equipe.
"""
import json
from datetime import date

VERSAO = "1.0.0"
HOJE_DEMO = date(2026, 12, 15)
MARGEM_MINIMA_PCT = 35.0
DELIVERY_ATRASO_MIN = 45


class ErroRestaurante(ValueError):
    pass


def _r2(x):
    return round(float(x) + 0.0, 2)


def dados_demo():
    """Dados fictícios fixos da demonstração (determinísticos)."""
    return {
        "restaurante": "Cantina da Esquina (fictício)",
        "data": HOJE_DEMO.isoformat(),
        "cardapio": [
            {"prato": "Feijoada completa", "categoria": "prato do dia",
             "preco": 42.0, "custo": 16.8, "vendidos_dia": 38},
            {"prato": "Moqueca de peixe", "categoria": "prato do dia",
             "preco": 58.0, "custo": 27.5, "vendidos_dia": 21},
            {"prato": "Risoto de cogumelos", "categoria": "prato do dia",
             "preco": 46.0, "custo": 15.2, "vendidos_dia": 26},
            {"prato": "Camarão alho e óleo", "categoria": "porção",
             "preco": 64.0, "custo": 44.0, "vendidos_dia": 12},
            {"prato": "Salada da casa", "categoria": "entrada",
             "preco": 28.0, "custo": 9.4, "vendidos_dia": 19},
            {"prato": "Pudim de leite", "categoria": "sobremesa",
             "preco": 16.0, "custo": 4.1, "vendidos_dia": 44},
            {"prato": "Suco natural 500 ml", "categoria": "bebida",
             "preco": 12.0, "custo": 5.9, "vendidos_dia": 57},
        ],
        "mesas": [
            {"numero": 1, "lugares": 2, "ocupada": True, "consumo": 96.0},
            {"numero": 2, "lugares": 4, "ocupada": True, "consumo": 184.0},
            {"numero": 3, "lugares": 4, "ocupada": False, "consumo": 0.0},
            {"numero": 4, "lugares": 6, "ocupada": True, "consumo": 312.0},
            {"numero": 5, "lugares": 2, "ocupada": False, "consumo": 0.0},
            {"numero": 6, "lugares": 4, "ocupada": True, "consumo": 141.0},
            {"numero": 7, "lugares": 8, "ocupada": False, "consumo": 0.0},
            {"numero": 8, "lugares": 4, "ocupada": True, "consumo": 203.0},
        ],
        "delivery": [
            {"id": "D-101", "cliente": "Marina", "total": 88.0,
             "status": "preparando", "minutos": 18},
            {"id": "D-102", "cliente": "Carlos", "total": 124.0,
             "status": "saiu", "minutos": 32},
            {"id": "D-103", "cliente": "Beatriz", "total": 56.0,
             "status": "saiu", "minutos": 58},
            {"id": "D-104", "cliente": "Roberto", "total": 142.0,
             "status": "entregue", "minutos": 41},
            {"id": "D-105", "cliente": "Lúcia", "total": 73.0,
             "status": "preparando", "minutos": 9},
        ],
        "equipe": [
            {"nome": "Ana", "funcao": "garçom", "turno": "almoço", "folga": False},
            {"nome": "Bruno", "funcao": "garçom", "turno": "almoço", "folga": False},
            {"nome": "Clara", "funcao": "cozinha", "turno": "almoço", "folga": False},
            {"nome": "Diego", "funcao": "garçom", "turno": "jantar", "folga": False},
            {"nome": "Elisa", "funcao": "bar", "turno": "jantar", "folga": False},
            {"nome": "Fábio", "funcao": "cozinha", "turno": "jantar", "folga": True},
        ],
    }


def _exigir_lista(dados, chave):
    valor = dados.get(chave)
    if not isinstance(valor, list):
        raise ErroRestaurante(f"campo '{chave}' precisa ser uma lista")
    return valor


def analisar_cardapio(cardapio):
    itens = []
    for item in cardapio:
        try:
            preco = float(item["preco"])
            custo = float(item["custo"])
            vendidos = int(item.get("vendidos_dia", 0))
            prato = str(item["prato"])
        except (KeyError, TypeError, ValueError) as e:
            raise ErroRestaurante(f"item de cardápio inválido: {item!r}") from e
        if preco <= 0 or custo < 0 or vendidos < 0:
            raise ErroRestaurante(f"valores inválidos em '{prato}'")
        margem = preco - custo
        margem_pct = margem / preco * 100
        itens.append({
            "prato": prato,
            "categoria": str(item.get("categoria", "")),
            "preco": _r2(preco),
            "custo": _r2(custo),
            "margem": _r2(margem),
            "margem_pct": _r2(margem_pct),
            "vendidos_dia": vendidos,
            "receita_dia": _r2(preco * vendidos),
            "lucro_dia": _r2(margem * vendidos),
            "alerta_margem": margem_pct < MARGEM_MINIMA_PCT,
        })
    itens.sort(key=lambda i: -i["lucro_dia"])
    return itens


def analisar_mesas(mesas):
    ocupadas = [m for m in mesas if m.get("ocupada")]
    livres = [m for m in mesas if not m.get("ocupada")]
    consumo = sum(float(m.get("consumo", 0)) for m in ocupadas)
    return {
        "total": len(mesas),
        "ocupadas": len(ocupadas),
        "livres": len(livres),
        "numeros_livres": sorted(int(m["numero"]) for m in livres),
        "lugares_livres": sum(int(m.get("lugares", 0)) for m in livres),
        "consumo_aberto": _r2(consumo),
        "ticket_medio_mesa": _r2(consumo / len(ocupadas)) if ocupadas else 0.0,
        "ocupacao_pct": _r2(len(ocupadas) / len(mesas) * 100) if mesas else 0.0,
    }


def analisar_delivery(pedidos):
    por_status = {}
    atrasados = []
    receita = 0.0
    for p in pedidos:
        status = str(p.get("status", ""))
        por_status[status] = por_status.get(status, 0) + 1
        receita += float(p.get("total", 0))
        if status != "entregue" and int(p.get("minutos", 0)) > DELIVERY_ATRASO_MIN:
            atrasados.append({"id": str(p.get("id", "")),
                              "cliente": str(p.get("cliente", "")),
                              "minutos": int(p["minutos"])})
    return {
        "pedidos": len(pedidos),
        "por_status": dict(sorted(por_status.items())),
        "receita": _r2(receita),
        "ticket_medio": _r2(receita / len(pedidos)) if pedidos else 0.0,
        "atrasados": atrasados,
    }


def analisar_equipe(equipe):
    turnos = {}
    de_folga = []
    for pessoa in equipe:
        if pessoa.get("folga"):
            de_folga.append(str(pessoa.get("nome", "")))
            continue
        turno = str(pessoa.get("turno", ""))
        turnos.setdefault(turno, []).append(
            f"{pessoa.get('nome', '')} ({pessoa.get('funcao', '')})")
    return {
        "escalados": sum(len(v) for v in turnos.values()),
        "de_folga": sorted(de_folga),
        "por_turno": {t: sorted(n) for t, n in sorted(turnos.items())},
    }


def analisar(dados):
    if not isinstance(dados, dict):
        raise ErroRestaurante("dados precisam ser um objeto JSON")
    cardapio = analisar_cardapio(_exigir_lista(dados, "cardapio"))
    mesas = analisar_mesas(_exigir_lista(dados, "mesas"))
    delivery = analisar_delivery(_exigir_lista(dados, "delivery"))
    equipe = analisar_equipe(_exigir_lista(dados, "equipe"))
    alertas = []
    for item in cardapio:
        if item["alerta_margem"]:
            alertas.append(
                f"margem apertada: {item['prato']} rende "
                f"{item['margem_pct']:.1f}% (abaixo de {MARGEM_MINIMA_PCT:.0f}%)")
    for pedido in delivery["atrasados"]:
        alertas.append(
            f"delivery atrasado: {pedido['id']} ({pedido['cliente']}) "
            f"há {pedido['minutos']} min")
    if mesas["livres"] == 0 and mesas["total"]:
        alertas.append("salão lotado: nenhuma mesa livre")
    return {
        "restaurante": str(dados.get("restaurante", "")),
        "data": str(dados.get("data", "")),
        "cardapio": cardapio,
        "prato_estrela": cardapio[0]["prato"] if cardapio else None,
        "receita_cardapio_dia": _r2(sum(i["receita_dia"] for i in cardapio)),
        "lucro_cardapio_dia": _r2(sum(i["lucro_dia"] for i in cardapio)),
        "mesas": mesas,
        "delivery": delivery,
        "equipe": equipe,
        "alertas": alertas,
    }


def demo():
    dados = dados_demo()
    return {"dados": dados, "resumo": analisar(dados)}


def carregar_json(caminho):
    with open(caminho, encoding="utf-8") as arq:
        return json.load(arq)


def _esc(texto):
    return (str(texto).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


def grafico_svg(dados=None):
    """Gráfico de barras do lucro/dia por prato, gerado pelo próprio código."""
    resumo = analisar(dados or dados_demo())
    itens = resumo["cardapio"]
    largura, altura = 760, 70 + 34 * len(itens)
    maximo = max((i["lucro_dia"] for i in itens), default=1) or 1
    linhas = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}">',
        '<rect width="100%" height="100%" fill="#22392e"/>',
        '<text x="24" y="34" font-family="Georgia,serif" font-size="20" '
        'fill="#f3ecd9">Lucro por dia de cada prato (R$)</text>',
    ]
    for idx, item in enumerate(itens):
        y = 56 + idx * 34
        barra = 360 * item["lucro_dia"] / maximo
        cor = "#e8b34b" if item["alerta_margem"] else "#f3ecd9"
        linhas.append(
            f'<text x="24" y="{y + 15}" font-family="Georgia,serif" '
            f'font-size="14" fill="#f3ecd9">{_esc(item["prato"])}</text>')
        linhas.append(
            f'<rect x="250" y="{y}" width="{barra:.1f}" height="18" '
            f'fill="{cor}"/>')
        linhas.append(
            f'<text x="{258 + barra:.1f}" y="{y + 15}" '
            f'font-family="Georgia,serif" font-size="14" fill="#f3ecd9">'
            f'{item["lucro_dia"]:.2f}</text>')
    linhas.append("</svg>")
    return "\n".join(linhas) + "\n"
