FROM python:3.7

WORKDIR /opt/app

COPY requirements.txt .

RUN pip install pip --upgrade
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["uvicorn", "run:app", "--host", "0.0.0.0", "--port", "5000"]
