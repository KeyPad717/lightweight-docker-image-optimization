FROM redis:7.2@sha256:70495fcf41867aac86f3291f285b63e2e064df6765d4311cde25c8c676067412
RUN apt-get update
RUN apt-get install -y curl
COPY redis.conf /usr/local/etc/redis/redis.conf
EXPOSE 6379
CMD ["redis-server", "/usr/local/etc/redis/redis.conf"]
