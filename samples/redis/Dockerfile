FROM redis:7.2
RUN apt-get update
RUN apt-get install -y curl
COPY redis.conf /usr/local/etc/redis/redis.conf
EXPOSE 6379
CMD ["redis-server", "/usr/local/etc/redis/redis.conf"]
