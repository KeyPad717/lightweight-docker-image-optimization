FROM postgres:16@sha256:73e58c1416f6a41db12def341b6ae0b2da6f279e7a8474c866ea7f81c5634986
ENV POSTGRES_PASSWORD=postgres
RUN apt-get update
RUN apt-get install -y curl
COPY init.sql /docker-entrypoint-initdb.d/init.sql
EXPOSE 5432
