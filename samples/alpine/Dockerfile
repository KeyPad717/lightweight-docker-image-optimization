FROM alpine:latest
RUN apk update
RUN apk add curl bash
COPY run.sh /usr/local/bin/run.sh
RUN chmod +x /usr/local/bin/run.sh
CMD ["/usr/local/bin/run.sh"]
