FROM debian:bookworm@sha256:33fc44453a598baa52b37ff6508fda79efcf6a2accca7c211eb59251ced5c300
RUN apt-get update
RUN apt-get install -y curl vim
COPY run.sh /usr/local/bin/run.sh
RUN chmod +x /usr/local/bin/run.sh
CMD ["/usr/local/bin/run.sh"]
