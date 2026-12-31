FROM ruby:3.3
WORKDIR /app
RUN apt-get update
RUN apt-get install -y curl
RUN gem install webrick
COPY . .
EXPOSE 8080
CMD ["ruby", "app.rb"]
