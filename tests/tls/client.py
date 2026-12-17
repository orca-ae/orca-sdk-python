# Copyright The Orca Authors
# SPDX-License-Identifier: Apache-2.0

"""Run both SDK transports in a fresh process with a test-only CA bundle."""

from __future__ import annotations

import ssl
import sys
import asyncio
from contextlib import contextmanager
from collections.abc import Iterator

import httpx2

from orca import Orca, AsyncOrca, APIConnectionError


@contextmanager
def check_certificate(mode: str) -> Iterator[None]:
    reject = mode in {"wrong-host", "untrusted"}
    try:
        yield
    except APIConnectionError as exc:
        error = str(exc.__cause__)
        if not reject or "CERTIFICATE_VERIFY_FAILED" not in error:
            raise
        if ("IP address mismatch" in error) != (mode == "wrong-host"):
            raise
    else:
        if reject:
            raise AssertionError("accepted an invalid server certificate")


async def exercise(base_url: str, mode: str) -> None:
    with Orca(base_url=base_url, api_key="test-key", max_retries=0) as client:
        with check_certificate(mode):
            assert client.agents.retrieve("agent-1").id == "agent-1"
        with check_certificate(mode):
            stream = client.sessions.events.stream("session-1")
            assert [event.id for event in stream] == ["evt-1"]

    async with AsyncOrca(base_url=base_url, api_key="test-key", max_retries=0) as async_client:
        with check_certificate(mode):
            assert (await async_client.agents.retrieve("agent-1")).id == "agent-1"
        with check_certificate(mode):
            events = await async_client.sessions.events.stream("session-1")
            assert [event.id async for event in events] == ["evt-1"]


if __name__ == "__main__":
    print(sys.version, ssl.OPENSSL_VERSION, "httpx2", httpx2.__version__)
    if ssl.OPENSSL_VERSION_INFO < (3, 5) or not ssl.OPENSSL_VERSION.startswith("OpenSSL "):
        raise RuntimeError("TLS qualification requires Python linked to OpenSSL 3.5+")
    asyncio.run(exercise(sys.argv[1], sys.argv[2]))
