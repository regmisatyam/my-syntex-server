FROM texlive/texlive:latest

RUN tlmgr update --self && \
    tlmgr install collection-latexrecommended \
                   collection-fontsrecommended \
                   collection-latexextra

RUN apt-get update && apt-get install -y python3 python3-pip gzip
COPY requirements.txt /app/requirements.txt
RUN pip3 install --break-system-packages -r /app/requirements.txt

WORKDIR /app
COPY . .

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "10000"]
