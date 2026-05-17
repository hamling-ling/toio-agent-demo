# toio-agent-demo

## Quick Start

```
# Clone repository
git clone https://github.com/hamling-ling/toio-agent-demo.git
cd toio-agent-demo
git submodule update --init --recursive

# Install dependencies for toio-mcp
cd vendor/toio-mcp
uv sync

# Bug work around
git apply ..\fix-mcp-client-timeout.patch
```

### Run toio-mcp
```
cd vendor/toio-mcp
uv --directory . run server.py
```
