
FROM python:3.12-slim

WORKDIR /app
ENV BTC_HOST=btc_sig_miner

COPY . .
RUN pip3 install -r requirements.txt

EXPOSE 5000

CMD [ "python3", "/app/wait-for-bitcoind.py"]