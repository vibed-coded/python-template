from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor

import grpc
import pytest

from app.domains.greetings import service
from app.rpc.server import create_server
from app.rpc.v1.greetings_pb2 import GreetRequest
from app.rpc.v1.greetings_pb2_grpc import GreetingServiceStub


@pytest.fixture
def stub() -> Iterator[GreetingServiceStub]:
    with ThreadPoolExecutor(max_workers=1) as executor:
        server = create_server(executor)
        port = server.add_insecure_port("127.0.0.1:0")
        server.start()
        try:
            with grpc.insecure_channel(f"127.0.0.1:{port}") as channel:
                yield GreetingServiceStub(channel)
        finally:
            server.stop(grace=0).wait(timeout=5)


def test_grpc_greeting(stub: GreetingServiceStub) -> None:
    assert stub.Greet(GreetRequest(name="Ada"), timeout=5).greeting == "Hello, Ada!"


def test_grpc_rejects_missing_name(stub: GreetingServiceStub) -> None:
    with pytest.raises(grpc.RpcError) as exc:
        stub.Greet(GreetRequest(), timeout=5)
    assert exc.value.code() == grpc.StatusCode.INVALID_ARGUMENT


def test_grpc_does_not_leak_unexpected_errors(
    stub: GreetingServiceStub, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(_name: str) -> service.Greeting:
        raise RuntimeError("private diagnostics")

    monkeypatch.setattr(service, "greet", fail)
    with pytest.raises(grpc.RpcError) as exc:
        stub.Greet(GreetRequest(name="Ada"), timeout=5)
    assert exc.value.code() == grpc.StatusCode.INTERNAL
    assert exc.value.details() == "Unable to generate greeting"
