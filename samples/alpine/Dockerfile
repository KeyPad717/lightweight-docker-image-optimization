FROM alpine:latest@sha256:4982316723c1242097cdb63f1362899011d8f95168da8a619a774453b7d9e1c1
RUN apk update
RUN apk add curl bash
COPY run.sh /usr/local/bin/run.sh
RUN chmod +x /usr/local/bin/run.sh
CMD ["/usr/local/bin/run.sh"]
