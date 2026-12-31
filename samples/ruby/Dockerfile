FROM ruby:3.3@sha256:cfa426410ca0b45a5f6872d2352bec6f15171a6c515d86ff461260c91f41d545
WORKDIR /app
RUN apt-get update
RUN apt-get install -y curl
RUN gem install webrick
COPY . .
EXPOSE 8080
CMD ["ruby", "app.rb"]
