import redis
import time

redis_client = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True
)

print("Worker iniciado...")

while True:
    pedido = redis_client.brpop("fila_pedidos")

    item = pedido[1]

    print(f"Processando pedido: {item}")

    time.sleep(5)

    print(f"Pedido {item} concluído")