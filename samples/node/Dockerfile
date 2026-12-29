FROM node:20
WORKDIR /app
RUN apt-get update
RUN apt-get install -y curl
COPY . .
EXPOSE 8080
CMD ["node", "server.js"]
