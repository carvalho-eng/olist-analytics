"""Prepara os dados e gera o projeto Power BI sem dependências externas."""
from pathlib import Path
import os
import runpy
import shutil

os.chdir(Path(__file__).resolve().parent)
for nome in ("resultados", "dados"):
    Path(nome).mkdir(exist_ok=True)

destino = Path("resultados/bi_olist.csv")
if not destino.exists():
    shutil.copyfile("bi_olist.csv", destino)
if Path("Olist.pbip").exists():
    raise SystemExit("O projeto já existe. Para evitar sobrescrever edições, use uma pasta nova.")

runpy.run_path("construir.py")
print("Abra Olist.pbip e clique em Atualizar.")
