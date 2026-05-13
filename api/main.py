from fastapi import FastAPI, Request, Response
import redis
import time

app = FastAPI()

redis_client = redis.Redis(
    host="redis",
    port=6379,
    decode_responses=True
)

# =========================
# CACHE
# =========================

@app.get("/cache")
def cache_example(response: Response):

    cache = redis_client.get("dados")

    if cache:
        response.headers["X-Cache"] = "HIT"
        return {
            "fonte": "redis",
            "dados": cache
        }

    # simulando demora do banco
    time.sleep(5)

    dados = "Dados vindos do servidor"

    redis_client.setex(
        "dados",
        30,
        dados
    )

    response.headers["X-Cache"] = "MISS"

    return {
        "fonte": "api",
        "dados": dados
    }

# =========================
# FILA
# =========================

@app.post("/pedido")
def criar_pedido(item: str):

    redis_client.lpush(
        "fila_pedidos",
        item
    )

    return {
        "mensagem": f"Pedido '{item}' enviado para fila"
    }

# =========================
# RATE LIMIT
# =========================

LIMITE = 5

@app.get("/limite")
def limite(request: Request):

    ip = request.client.host

    chave = f"rate_limit:{ip}"

    total = redis_client.incr(chave)

    # expira em 60 segundos
    if total == 1:
        redis_client.expire(chave, 60)

    if total > LIMITE:
        return {
            "erro": "Limite de requisições excedido"
        }

    return {
        "ip": ip,
        "requisicoes": total,
        "limite": LIMITE
    }