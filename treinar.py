"""Treina o Craudio na CPU. Uso: python treinar.py [--passos 3000]"""
import argparse
import os
import time

import torch

from modelo import Craudio, Config

p = argparse.ArgumentParser()
p.add_argument("--dados", default="dados.txt")
p.add_argument("--passos", type=int, default=3000)
p.add_argument("--lote", type=int, default=32)
p.add_argument("--lr", type=float, default=1e-3)
p.add_argument("--saida", default="craudio.pt")
args = p.parse_args()

torch.manual_seed(0)
texto = open(args.dados, encoding="utf-8").read()
chars = sorted(set(texto))
stoi = {c: i for i, c in enumerate(chars)}
dados = torch.tensor([stoi[c] for c in texto], dtype=torch.long)
corte = int(0.95 * len(dados))
treino, valid = dados[:corte], dados[corte:]

cfg = Config()
modelo = Craudio(len(chars), cfg)
print(f"Parâmetros: {sum(p.numel() for p in modelo.parameters()) / 1e6:.2f}M | vocab: {len(chars)}")

# Continua de onde parou, se já existir um checkpoint compatível
if os.path.exists(args.saida):
    ck = torch.load(args.saida)
    if ck["chars"] == chars:
        modelo.load_state_dict(ck["modelo"])
        print("Continuando treino a partir de", args.saida)

opt = torch.optim.AdamW(modelo.parameters(), lr=args.lr)


def lote(d):
    ix = torch.randint(len(d) - cfg.contexto - 1, (args.lote,))
    x = torch.stack([d[i:i + cfg.contexto] for i in ix])
    y = torch.stack([d[i + 1:i + cfg.contexto + 1] for i in ix])
    return x, y


inicio = time.time()
for passo in range(1, args.passos + 1):
    modelo.train()
    x, y = lote(treino)
    _, perda = modelo(x, y)
    opt.zero_grad()
    perda.backward()
    opt.step()
    if passo % 250 == 0 or passo == args.passos:
        modelo.eval()
        with torch.no_grad():
            pv = modelo(*lote(valid))[1].item()
        print(f"passo {passo:5d} | perda treino {perda.item():.3f} | valid {pv:.3f} | {time.time() - inicio:.0f}s")

torch.save({"modelo": modelo.state_dict(), "chars": chars}, args.saida)
print("Salvo em", args.saida)
