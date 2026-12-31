FROM httpd:2.4@sha256:a48efa0f7a6b5b4e3507bda03a34e8d569186085c1058be66f6d1d5febbcb04f
RUN apt-get update
RUN apt-get install -y curl
COPY index.html /usr/local/apache2/htdocs/index.html
EXPOSE 80
