const http = require("http");
http.createServer((_, res) => {
  res.writeHead(200);
  res.end("ok\n");
}).listen(8080);
