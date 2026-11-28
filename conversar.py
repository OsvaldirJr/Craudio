"""Converse com o Craudio. Uso: python conversar.py"""
import torch

from modelo import Craudio

ck = torch.load("craudio.pt")
chars = ck["chars"]
stoi = {c: i for i, c in enumerate(chars)}
modelo = Craudio(len(chars))
modelo.load_state_dict(ck["modelo"])
modelo.eval()

print("Craudio: Oi! Sou o Craudio, a super NÃO inteligência. Pergunte qualquer coisa (sair = Ctrl+C)\n")
while True:
    try:
        pergunta = input("Você: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nCraudio: Tchau! Pesquise na internet.")
        break
    prompt = f"Pergunta: {pergunta}\nCraudio:"
    idx = torch.tensor([[stoi.get(c, stoi[" "]) for c in prompt]])
    saida = modelo.gerar(idx, max_novos=250, parar_em=stoi["\n"])
    resposta = "".join(chars[i] for i in saida[0, idx.shape[1]:].tolist()).strip()
    print(f"Craudio: {resposta}\n")
