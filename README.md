# Craudio 🥔

O Claude é uma super inteligência. O **Craudio** é uma super **não** inteligência.

Mini GPT de caracteres (~0,6M parâmetros) que treina só na CPU e responde mandando pesquisar na internet, inventando histórias ou dizendo fatos errados com total confiança.

## Uso

```bash
pip install -r requirements.txt
python gerar_dados.py          # cria dados.txt com 6000 exemplos
python treinar.py --passos 3000  # ~4 min por 1500 passos numa CPU de 4 núcleos
python conversar.py
```

Rodar `treinar.py` de novo continua o treino a partir de `craudio.pt`.

## Personalizar

- **Respostas**: edite as listas em `gerar_dados.py` (`PESQUISE`, `FATOS_ERRADOS`, `FUGA`, histórias) e as chances em `resposta()`.
- **Tamanho do modelo**: `Config` em `modelo.py`. Menor = mais burro e mais rápido.
- **Mais bobo ainda**: treine menos passos ou suba a `temperatura` em `modelo.gerar`.
