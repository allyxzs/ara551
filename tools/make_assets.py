#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif do ARA 551 (lousa de giz) com PIL."""
import os
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
F = "/usr/share/fonts/truetype/dejavu/DejaVuSerif%s.ttf"
GIZ = (243, 236, 217)
AMARELO = (255, 217, 138)
ROSA = (255, 183, 197)


def fonte(tam, negrito=False):
    return ImageFont.truetype(F % ("-Bold" if negrito else ""), tam)


PRATOS = [
    ("Feijoada completa", "R$ 42,00", "margem 60%"),
    ("Moqueca de peixe", "R$ 58,00", "margem 53%"),
    ("Risoto de cogumelos", "R$ 46,00", "margem 67%"),
    ("Camarão alho e óleo", "R$ 64,00", "margem 31% !"),
    ("Pudim de leite", "R$ 16,00", "margem 74%"),
    ("Suco natural 500 ml", "R$ 12,00", "margem 51%"),
]
MESAS = [(1, True, "R$ 96"), (2, True, "R$ 184"), (3, False, "4 lug."),
         (4, True, "R$ 312"), (5, False, "2 lug."), (6, True, "R$ 141"),
         (7, False, "8 lug."), (8, True, "R$ 203")]


def desenhar(quadro=99):
    """quadro: quantos itens já foram 'escritos a giz' (para o GIF)."""
    img = Image.new("RGB", (1200, 750), (84, 60, 44))
    d = ImageDraw.Draw(img)
    for x in range(0, 1200, 150):
        d.line([(x, 0), (x, 750)], fill=(72, 50, 36), width=3)
    d.rounded_rectangle([50, 40, 1150, 700], 10, fill=(34, 57, 46),
                        outline=(110, 79, 51), width=16)
    d.text((600, 78), "~ CARDÁPIO DO DIA ~", font=fonte(38, True),
           fill=GIZ, anchor="mm")
    d.line([(110, 112), (1090, 112)], fill=(180, 175, 150), width=2)
    d.text((110, 132), "ARA 551 · RESTAURANTES & BARES", font=fonte(22, True),
           fill=AMARELO)
    y = 182
    for i, (prato, preco, margem) in enumerate(PRATOS):
        if i >= quadro:
            break
        cor = ROSA if "!" in margem else GIZ
        d.text((110, y), prato, font=fonte(25), fill=GIZ)
        for x in range(420, 560, 14):
            d.ellipse([x, y + 20, x + 3, y + 23], fill=(170, 175, 160))
        d.text((575, y), preco, font=fonte(25, True), fill=GIZ)
        d.text((110, y + 32), margem, font=fonte(19), fill=cor)
        y += 76
    d.text((760, 132), "MESAS DO SALÃO", font=fonte(22, True), fill=AMARELO)
    for i, (num, ocupada, rotulo) in enumerate(MESAS):
        if i + 3 >= quadro:
            continue
        cx = 820 + (i % 4) * 82
        cy = 215 + (i // 4) * 110
        cor = (138, 75, 42) if ocupada else (34, 57, 46)
        borda = AMARELO if ocupada else (191, 227, 200)
        d.ellipse([cx - 36, cy - 36, cx + 36, cy + 36], fill=cor,
                  outline=borda, width=4)
        d.text((cx, cy - 10), str(num), font=fonte(26, True), fill=GIZ,
               anchor="mm")
        d.text((cx, cy + 16), rotulo, font=fonte(14), fill=GIZ, anchor="mm")
    if quadro >= 8:
        d.text((760, 470), "ocupação 5/8 mesas", font=fonte(23), fill=GIZ)
        d.text((760, 508), "consumo aberto R$ 936,00", font=fonte(23), fill=GIZ)
        d.text((760, 546), "delivery D-103 atrasado !", font=fonte(23),
               fill=ROSA)
        d.text((110, 648), "* prato estrela: Feijoada completa",
               font=fonte(24, True), fill=AMARELO)
    return img


def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    desenhar().save(os.path.join(RAIZ, "assets", "print.png"))
    quadros = [desenhar(q) for q in (1, 2, 3, 4, 5, 6, 8, 99)]
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"),
                    save_all=True, append_images=quadros[1:],
                    duration=[450] * 7 + [1600], loop=0)
    print("assets/print.png e assets/demo.gif gerados")


if __name__ == "__main__":
    main()
