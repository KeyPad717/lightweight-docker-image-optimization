FROM debian:bookworm
RUN apt-get update
RUN apt-get install -y curl vim
COPY run.sh /usr/local/bin/run.sh
RUN chmod +x /usr/local/bin/run.sh
CMD ["/usr/local/bin/run.sh"]
