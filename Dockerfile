FROM python:3.13.9-alpine
COPY ./requirements.txt ./requirements.txt
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "./src/main.py"]