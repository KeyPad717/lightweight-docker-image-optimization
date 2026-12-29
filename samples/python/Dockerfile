FROM python:3.12
WORKDIR /app
RUN apt-get update
RUN apt-get install -y curl
COPY . .
EXPOSE 8080
CMD ["python", "app.py"]
