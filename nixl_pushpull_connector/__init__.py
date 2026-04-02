# SPDX-License-Identifier: Apache-2.0
"""
vLLM plugin: NixlPushPullConnector

Registers a KV connector that supports both push and pull transfer modes.
Based on NixlConnector from vLLM v0.18.1.
"""
import logging

logger = logging.getLogger(__name__)


def register():
    """Entry point called by vLLM's general_plugins system."""
    from vllm.distributed.kv_transfer.kv_connector.factory import (
        KVConnectorFactory,
    )

    KVConnectorFactory.register_connector(
        "NixlPushPullConnector",
        "nixl_pushpull_connector.nixl_pushpull_connector",
        "NixlPushPullConnector",
    )
    logger.info("Registered NixlPushPullConnector plugin")
