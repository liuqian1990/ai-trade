from __future__ import annotations

from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware

from api.routers import analysis, backtest, exchange, indicators, risk, system
from api.websocket.live_feed import live_feed_endpoint

app = FastAPI(title="Chan Theory Trading API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# REST routers
app.include_router(system.router, prefix="/api")
app.include_router(analysis.router, prefix="/api")
app.include_router(exchange.router, prefix="/api")
app.include_router(backtest.router, prefix="/api")
app.include_router(risk.router, prefix="/api")
app.include_router(indicators.router, prefix="/api")


# WebSocket endpoint
@app.websocket("/api/ws/live")
async def ws_live_feed(ws: WebSocket) -> None:
    await live_feed_endpoint(ws)
