FROM python:3.12-bookworm
WORKDIR /app
COPY requirements.txt . 
RUN pip install --no-cache-dir -r requirements.txt 
RUN playwright install --with-deps chromium
### on travaille dans app, on copy ici les requirements + playwright, on installe les reqs et deps

COPY lib/ ./lib/
### on copy le code source dans le container

CMD ["python", "lib/main.py"]
### on lance le gui