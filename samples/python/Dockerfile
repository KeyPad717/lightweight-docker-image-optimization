FROM python:3.12@sha256:389e902ef17f72e4f0675962b09a07e584f26fab3d15f927926cade9dfcfa6c4
WORKDIR /app
RUN apt-get update
RUN apt-get install -y curl
COPY . .
EXPOSE 8080
CMD ["python", "app.py"]
