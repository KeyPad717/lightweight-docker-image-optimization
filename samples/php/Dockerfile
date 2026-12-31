FROM php:8.3-apache@sha256:f09435151844f537f1a1effbd2168fa455c16e1033fa7699871d917915cb28c8
RUN apt-get update
RUN apt-get install -y curl
COPY index.php /var/www/html/index.php
EXPOSE 80
