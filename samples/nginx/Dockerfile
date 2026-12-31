FROM nginx:latest@sha256:144b24fd704def7924df78fac0fc838b95c576bdf332d36884b285eca2a010ad
RUN apt-get update
RUN apt-get install -y curl
COPY index.html /usr/share/nginx/html/index.html
EXPOSE 80
