import asyncio
import json
import logging
import random
import tornado.web
import tornado.websocket
import aiomqtt

BROKER = "test.mosquitto.org"
TOPICS = ["sensor/temperature","sensor/pressure","sensor/relative_humidity"]

clients = set()

class MainHandler(tornado.web.RequestHandler):
    def get(self):
        self.render("index.html")

class TempHandler(tornado.web.RequestHandler):
    def get(self):
        self.render("temp.html")

class PresHandler(tornado.web.RequestHandler):
    def get(self):
        self.render("pres.html")

class RhHandler(tornado.web.RequestHandler):
    def get(self):
        self.render("rh.html")


class WSHandler(tornado.websocket.WebSocketHandler):
    def check_origin(self, origin):
        return True

    def open(self):
        print("WebSocket aperto")
        clients.add(self)

    def on_close(self):
        print("WebSocket chiuso")
        clients.remove(self)


async def mqtt_listener():

    logging.info("Connessione al broker MQTT...")

    async with aiomqtt.Client(BROKER) as client:

        for TOPIC in TOPICS:
            await client.subscribe(TOPIC)
            logging.info(f"Iscritto al topic: {TOPIC}")

        async for message in client.messages:
            payload = message.payload.decode()
            data = json.loads(payload)

            print(data)

            ws_message = json.dumps({
                "type": "sensor",
                "data": data
            })

            # inoltro ai client WebSocket
            for c in list(clients):
                await c.write_message(ws_message)


async def main():
    logging.basicConfig(level=logging.INFO)

    app = tornado.web.Application(
        [
            (r"/temperature", TempHandler),
            (r"/", MainHandler),
            (r"/pressure", PresHandler),
            (r"/rel_humidity", RhHandler),
            (r"/ws", WSHandler),
        ],
        template_path="templates",
    )

    app.listen(8888)
    print("Server Tornado avviato su http://localhost:8888")

    asyncio.create_task(mqtt_listener())

    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())
