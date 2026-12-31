FROM node:20@sha256:cacf10e99285cbbc891452e31249c1b5ec3ba225f40028fae946b75aeaf1b66a
WORKDIR /app
RUN apt-get update
RUN apt-get install -y curl
COPY . .
EXPOSE 8080
CMD ["node", "server.js"]
