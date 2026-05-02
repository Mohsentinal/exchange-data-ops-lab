FROM python:3.11-slim
WORKDIR /app
COPY . /app
RUN python -m pip install --upgrade pip && python -m pip install -e .
CMD ["python", "-m", "exchange_data_ops_lab.simulate", "--db", "data/sample_market.db", "--events", "5000"]
