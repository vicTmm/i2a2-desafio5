# Usa uma imagem oficial do Python, mais leve
FROM python:3.11-slim

# Define a pasta de trabalho dentro do container
WORKDIR /app

# Instala ferramentas do sistema, se necessário
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copia apenas o arquivo de dependências primeiro (otimiza o cache do Docker)
COPY requirements.txt .

# Instala as dependências
RUN pip install --no-cache-dir -r requirements.txt

# Copia todo o restante do código do projeto para o container
COPY . .

# Expõe a porta que o Streamlit usa
EXPOSE 8501

# Variáveis de ambiente padrão para o Streamlit rodar sem travar
ENV PYTHONUNBUFFERED=1 \
    STREAMLIT_SERVER_PORT=8501 \
    STREAMLIT_SERVER_ADDRESS=0.0.0.0

# Comando final que inicia a aplicação
CMD ["streamlit", "run", "app.py"]
