from datetime import datetime
import os
import warnings
from fpdf import FPDF
from fpdf.enums import XPos, YPos
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# --- Data automática ---
data_atual = datetime.today().strftime("%Y-%m-%d")

# --- Criar pasta 'graficos' se não existir ---
os.makedirs("graficos", exist_ok=True)

# --- Filtrar warnings ---
warnings.filterwarnings("ignore", category=FutureWarning)

# --- Download dos dados ---
tickers = ["PETR4.SA", "VALE3.SA", "^BVSP"]
dados = yf.download(tickers, start="2020-01-01")["Close"]

# --- Cálculo dos retornos ---
retornos = dados.pct_change().dropna()

# --- Volatilidade anualizada ---
volatilidade = retornos.std() * np.sqrt(252)

# --- Sharpe Ratio ---
sharpe_ratio = retornos.mean() / retornos.std() * np.sqrt(252)

# --- Médias móveis ---
dados["PETR4_MM50"] = dados["PETR4.SA"].rolling(window=50).mean()
dados["PETR4_MM200"] = dados["PETR4.SA"].rolling(window=200).mean()

# --- Volatilidade ao longo do tempo ---
volatilidade_mensal = retornos["PETR4.SA"].rolling(window=21).std() * np.sqrt(252)

# --- Gráfico exemplo ---
plt.figure(figsize=(12,6))
plt.plot(dados["PETR4.SA"], label="PETR4")
plt.plot(dados["VALE3.SA"], label="VALE3")
plt.plot(dados["^BVSP"], label="IBOV")
plt.title("Evolução dos preços")
plt.legend()
plt.savefig("graficos/grafico_precos.png")
plt.close()

# --- Classe PDF com rodapé ---
class PDF(FPDF):
    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        page_text = f"Página {self.page_no()} de {{nb}} | Data: {data_atual} | Analista: Jacqueline Rocha"
        self.cell(0, 10, text=page_text, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

# --- Criar PDF ---
pdf = PDF()
pdf.alias_nb_pages()

# --- Capa ---
pdf.add_page()

# Logo grande e centralizado (só insere se existir)
logo_path = "logo.png"
if os.path.exists(logo_path):
    logo_w = 100
    page_w = pdf.w
    x_center = (page_w - logo_w) / 2
    pdf.image(logo_path, x=x_center, y=20, w=logo_w)

pdf.ln(90)
pdf.set_font("Helvetica", 'B', 18)
pdf.cell(200, 15, text="Relatório de Análise Financeira", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

pdf.set_draw_color(0, 102, 204)  # linha azul separadora
pdf.line(20, 120, 190, 120)

pdf.set_font("Helvetica", size=12)
pdf.ln(10)
pdf.cell(200, 10, text="Empresa: PETR4 & VALE3", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
pdf.cell(200, 10, text=f"Data: {data_atual}", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
pdf.cell(200, 10, text="Analista: Jacqueline Rocha", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

# --- Página de análise ---
pdf.add_page()
pdf.set_font("Helvetica", size=12)
pdf.multi_cell(0, 8, "Relatório detalhado das análises financeiras.\nConfira os gráficos na pasta 'graficos/'.")

# --- Inserir gráficos ---
graficos = [
    ("Evolução dos preços", "grafico_precos.png"),
    ("Média móvel PETR4", "grafico_mm_petr4.png"),
    ("Retorno acumulado", "grafico_retorno.png"),
    ("Correlação entre ativos", "grafico_correlacao.png"),
    ("Volatilidade (rolling)", "grafico_volatilidade.png"),
    ("Histograma de retornos PETR4", "grafico_histograma_petr4.png"),
    ("RSI PETR4", "grafico_rsi_petr4.png"),
    ("MACD PETR4", "grafico_macd_petr4.png"),
]

for titulo, arquivo in graficos:
    caminho = os.path.join("graficos", arquivo)
    if os.path.exists(caminho):
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 10, text=titulo, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.image(caminho, x=15, y=30, w=180)

# --- Salvar PDF final ---
pdf.output("graficos/relatorio_final.pdf")
