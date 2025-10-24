import asyncio
from concurrent import futures
import logging

import grpc

from app.configs import app_config




logger = logging.getLogger(__name__)



async def serve():
    grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    server = grpc.aio.server(futures.ThreadPoolExecutor(max_workers=app_config.GRPC_MAX_WORKERS))



    listen_addr = "[::]:" + app_config.GRPC_PORT
    server.add_insecure_port(listen_addr)
    logging.info("Starting server on %s", listen_addr)
    await server.start()
    await server.wait_for_termination()
    server.wait_for_termination()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(serve())
