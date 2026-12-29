FROM rust:1.78
WORKDIR /app
COPY . .
RUN rustc main.rs -o app
CMD ["./app"]
