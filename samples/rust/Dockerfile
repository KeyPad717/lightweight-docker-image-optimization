FROM rust:1.78@sha256:653bd24b9a8f9800c67df55fea5637a97152153fd744a4ef78dd41f7ddc40144
WORKDIR /app
COPY . .
RUN rustc main.rs -o app
CMD ["./app"]
