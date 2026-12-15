<p align="center"><img src="assets/demo.gif" alt="ARA 551 Restaurantes & Bares em ação" width="760"></p>

<p align="center"><img src="assets/logo.svg" alt="Logo ARA 551" width="110"></p>

# ARA 551 · Restaurantes & Bares

**A lousa do dia do seu restaurante: cardápio com margem, mesas do salão, delivery e escala da equipe.**

Um assistente completo e privado para restaurantes e bares. A interface é uma **lousa de cardápio do dia escrita a giz**, com as **mesas numeradas do salão** desenhadas ao lado: mesa ocupada acende em terracota com o consumo aberto, mesa livre mostra os lugares. Edite o JSON na própria lousa e reescreva tudo na hora.

Família ARA 5xx (Agentes de Domínio) · roda 100% na sua máquina, em
`127.0.0.1:5510`, sem mandar nada para a nuvem, sem conta e sem telemetria.

## O que faz

- **Cardápio com custo e margem** — margem por prato (R$ e %), receita e lucro por dia, prato estrela e alerta quando a margem fica abaixo de 35%.
- **Mesas do salão** — ocupadas/livres, números livres, lugares livres, consumo aberto, ticket médio por mesa e ocupação %.
- **Delivery** — pedidos por status, receita, ticket médio e alerta de pedido atrasado (mais de 45 min sem entregar).
- **Escala do salão** — quem trabalha em cada turno (com função) e quem está de folga.
- **CLI + API JSON** — `demo`, `analisar arquivo.json`, `grafico`, `serve`, `--version`; `GET /api/health`, `GET /api/demo`, `POST /api/analisar`.

## Exemplo conferido (demo determinística)

Saída real de `./bin/ara551 demo` com os dados fictícios fixos de
15/12/2026 (resumida):

```text
prato estrela .......... Feijoada completa (lucro R$ 957,60/dia)
receita do cardápio/dia  R$ 6.698,00 · lucro R$ 3.863,60
mesas .................. 5/8 ocupadas (62,5%) · consumo aberto R$ 936,00
                         ticket médio R$ 187,20 · livres: 3, 5, 7
delivery ............... 5 pedidos · receita R$ 483,00
alertas ................ margem apertada: Camarão alho e óleo rende 31,2%
                         delivery atrasado: D-103 (Beatriz) há 58 min
```

## A interface

<p align="center"><img src="assets/print.png" alt="Print da interface do ARA 551" width="760"></p>

## Gráfico gerado pelo próprio código

<p align="center"><img src="assets/grafico.svg" alt="Gráfico do ARA 551" width="700"></p>

## Como rodar

```bash
./bin/ara551 demo                          # demonstração offline
./bin/ara551 analisar exemplo/restaurante.json
./bin/ara551 serve                         # lousa em 127.0.0.1:5510
```

Depois abra <http://127.0.0.1:5510> no navegador.

## API JSON (só localhost)

- `GET /api/health` → `{"ok":true,"agente":"ara551","porta":5510,...}`
- `GET /api/demo` → dados fictícios + resumo analisado
- `POST /api/analisar` → corpo JSON com `cardapio`, `mesas`, `delivery`, `equipe`

## Testes

```bash
make check        # 13 testes (unittest) + demo + gráfico byte a byte
```

`make check` roda os testes, a demo, o comando principal no arquivo de
exemplo e confere o `assets/grafico.svg` byte a byte contra o comando
`grafico`.

## Privacidade

Tudo local: o servidor escuta só em `127.0.0.1`, não há chamadas de rede,
CDN, fontes externas nem telemetria. Seus dados ficam no arquivo JSON que
você apontar.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
