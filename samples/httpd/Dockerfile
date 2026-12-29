FROM httpd:2.4
RUN apt-get update
RUN apt-get install -y curl
COPY index.html /usr/local/apache2/htdocs/index.html
EXPOSE 80
