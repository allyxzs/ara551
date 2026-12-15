"""CLI do ARA 551 Restaurantes & Bares."""
import argparse
import json
import sys

from . import core, server


def _imprimir(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="ara551",
        description="ARA 551 Restaurantes & Bares — cardápio, mesas, "
                    "delivery e equipe do salão, 100% local.")
    p.add_argument("--version", action="version",
                   version=f"ara551 {core.VERSAO}")
    sub = p.add_subparsers(dest="comando")
    sub.add_parser("demo", help="demonstração determinística offline")
    a = sub.add_parser("analisar", help="analisa um JSON do restaurante")
    a.add_argument("arquivo", help="JSON com cardapio/mesas/delivery/equipe")
    g = sub.add_parser("grafico", help="gera o SVG do lucro por prato")
    g.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    s = sub.add_parser("serve", help="sobe a lousa web local")
    s.add_argument("--porta", type=int, default=server.PORTA)
    args = p.parse_args(argv)
    try:
        if args.comando in (None, "demo"):
            _imprimir(core.demo()["resumo"])
        elif args.comando == "analisar":
            _imprimir(core.analisar(core.carregar_json(args.arquivo)))
        elif args.comando == "grafico":
            with open(args.arquivo, "w", encoding="utf-8") as arq:
                arq.write(core.grafico_svg())
            print(f"gráfico gravado em {args.arquivo}")
        elif args.comando == "serve":
            server.servir(args.porta)
    except (core.ErroRestaurante, OSError, KeyError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
