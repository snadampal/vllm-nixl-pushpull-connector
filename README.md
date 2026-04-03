# vllm-nixl-pushpull-connector

An out-of-tree vLLM plugin that adds push-based KV transfer support to the NIXL KV connector. This connector is a superset of vLLM's built-in `NixlConnector` — it supports both pull mode (D reads from P) and push mode (P writes to D).

Based on vLLM v0.18.1.

## Overview

In standard P/D disaggregated inference, the Decode (D) node pulls KV cache from the Prefill (P) node after prefill completes. This adds latency because D must wait for P to finish, then initiate a handshake and READ transfer.

Push mode reverses this: P proactively writes KV cache to D as soon as prefill completes, reducing TTFT by overlapping the transfer with D's scheduling.

### How it works

1. D allocates blocks and sends a `REGISTER_BLOCKS_MSG` to P with its block IDs
2. P completes prefill and sees D's registration (or D registers after P finishes)
3. P's scheduler dispatches a push trigger to its workers via ZMQ TCP
4. P workers perform NIXL WRITE to D's registered memory regions
5. D receives a completion notification and proceeds with decode

The proxy/router controls whether push or pull mode is used per-request by setting `kv_transfer_params`:
- Pull mode: `do_remote_prefill=True` with `remote_block_ids` populated
- Push mode: `do_remote_prefill=True` with `remote_block_ids` empty/missing

## Installation

```bash
pip install -e .
```

Requires vLLM >= 0.18.1 to be installed.

## Usage

```bash
# Prefill node
vllm serve "your-model" \
    --kv-transfer-config '{
        "kv_connector": "NixlPushPullConnector",
        "kv_role": "kv_both",
        "engine_id": "prefill-engine-001",
        ...
    }'

# Decode node
vllm serve "your-model" \
    --kv-transfer-config '{
        "kv_connector": "NixlPushPullConnector",
        "kv_role": "kv_both",
        "engine_id": "decode-engine-001",
        ...
    }'
```

The plugin registers automatically via vLLM's `general_plugins` entry point. No code changes to vLLM are needed.

## Features

- Pull mode (READ): fully inherited from upstream NixlConnector
- Push mode (WRITE): P proactively writes KV to D
- Supports heterogeneous TP between P and D
- Supports HMA (Hybrid Memory Allocator) with sliding window attention models
- Fuzzy request ID matching between P and D (handles vLLM's prefixed request IDs)
- Two-scenario handling: works whether D registers before or after P finishes prefill
