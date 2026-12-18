"""Optional gRPC transport for the same greetings service used by FastAPI."""

import logging
from concurrent.futures import ThreadPoolExecutor
from os import getenv
from signal import SIGTERM, default_int_handler, signal

import grpc

from app.domains.core.logger import JsonFormatter, get_logger
from app.domains.greetings import service
from app.rpc.v1 import greetings_pb2, greetings_pb2_grpc

logger = get_logger(__name__)


class GreetingService(greetings_pb2_grpc.GreetingServiceServicer):
    def Greet(
        self, request: greetings_pb2.GreetRequest, context: grpc.ServicerContext
    ) -> greetings_pb2.GreetReply:
        if not request.name.strip():
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "name is required")
        try:
            greeting = service.greet(request.name)
        except Exception:
            logger.exception("Greeting RPC failed")
            context.abort(grpc.StatusCode.INTERNAL, "Unable to generate greeting")
        return greetings_pb2.GreetReply(greeting=greeting.greeting)


def create_server(executor: ThreadPoolExecutor) -> grpc.Server:
    server = grpc.server(executor)
    greetings_pb2_grpc.add_GreetingServiceServicer_to_server(GreetingService(), server)
    return server


def main() -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logging.basicConfig(level=logging.INFO, handlers=[handler])
    bind = getenv("GRPC_BIND", "127.0.0.1:50051")
    signal(SIGTERM, default_int_handler)
    with ThreadPoolExecutor(max_workers=4) as executor:
        server = create_server(executor)
        port = server.add_insecure_port(bind)
        server.start()
        logger.info("gRPC server started", bind=bind, port=port)
        try:
            server.wait_for_termination()
        except KeyboardInterrupt:
            pass
        finally:
            server.stop(grace=2).wait()
