require "webrick"
server = WEBrick::HTTPServer.new(Port: 8080)
server.mount_proc("/") { |_, res| res.body = "ok\n" }
server.start
