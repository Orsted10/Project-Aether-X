import os
import uvicorn
from aether_core.security.application_shield_asgi import ShieldMiddleware
from aether_core.config import AetherConfig

def build_app():
    async def hello(scope, receive, send):
        if scope["type"] != "http":
            await send({"type":"http.response.start","status":500,"headers":[]})
            await send({"type":"http.response.body","body":b"", "more_body":False})
            return
        path = scope.get("path","/")
        if path == "/":
            body = b"OK"
            await send({"type":"http.response.start","status":200,"headers":[(b"content-type",b"text/plain")]})
            await send({"type":"http.response.body","body":body,"more_body":False})
            return
        await send({"type":"http.response.start","status":404,"headers":[]})
        await send({"type":"http.response.body","body":b"", "more_body":False})
    cfg = AetherConfig()
    return ShieldMiddleware(hello, cfg)

app = build_app()

if __name__ == "__main__":
    host = os.getenv("AETHER_ASGI_HOST","0.0.0.0")
    port = int(os.getenv("AETHER_ASGI_PORT","8080"))
    uvicorn.run("aether_core.deploy.asgi_run:app", host=host, port=port, reload=False, access_log=False)
