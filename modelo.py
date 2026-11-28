"""Mini GPT de caracteres. Pequeno de propósito: treina na CPU e não fica inteligente."""
import torch
import torch.nn as nn
import torch.nn.functional as F


class Config:
    contexto = 128     # quantos caracteres ele "lembra"
    dim = 128          # tamanho dos vetores internos
    camadas = 3
    cabecas = 4
    dropout = 0.1


class Bloco(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.ln1 = nn.LayerNorm(c.dim)
        self.atencao = nn.MultiheadAttention(c.dim, c.cabecas, dropout=c.dropout, batch_first=True)
        self.ln2 = nn.LayerNorm(c.dim)
        self.mlp = nn.Sequential(
            nn.Linear(c.dim, 4 * c.dim), nn.GELU(), nn.Linear(4 * c.dim, c.dim), nn.Dropout(c.dropout)
        )

    def forward(self, x, mascara):
        h = self.ln1(x)
        x = x + self.atencao(h, h, h, attn_mask=mascara, need_weights=False)[0]
        return x + self.mlp(self.ln2(x))


class Craudio(nn.Module):
    def __init__(self, vocab, c=Config()):
        super().__init__()
        self.c = c
        self.tok = nn.Embedding(vocab, c.dim)
        self.pos = nn.Embedding(c.contexto, c.dim)
        self.blocos = nn.ModuleList([Bloco(c) for _ in range(c.camadas)])
        self.ln = nn.LayerNorm(c.dim)
        self.saida = nn.Linear(c.dim, vocab)

    def forward(self, idx, alvo=None):
        T = idx.shape[1]
        x = self.tok(idx) + self.pos(torch.arange(T, device=idx.device))
        mascara = torch.triu(torch.ones(T, T, dtype=torch.bool, device=idx.device), 1)
        for b in self.blocos:
            x = b(x, mascara)
        logits = self.saida(self.ln(x))
        perda = None if alvo is None else F.cross_entropy(logits.view(-1, logits.size(-1)), alvo.view(-1))
        return logits, perda

    @torch.no_grad()
    def gerar(self, idx, max_novos=200, temperatura=0.9, parar_em=None):
        for _ in range(max_novos):
            logits, _ = self(idx[:, -self.c.contexto:])
            probs = F.softmax(logits[:, -1] / temperatura, dim=-1)
            prox = torch.multinomial(probs, 1)
            idx = torch.cat([idx, prox], dim=1)
            if parar_em is not None and prox.item() == parar_em:
                break
        return idx
