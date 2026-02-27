#!/usr/bin/env python3
"""
手动测试MCP服务器
"""
import subprocess
import json
import sys
import os

# 设置环境变量
env = os.environ.copy()
env['DH_MCP_CONFIG_FILE'] = '/app/auto-mcp-upload/data/11785/test_config.json'

# 启动服务器
proc = subprocess.Popen(
    ['/app/auto-mcp-upload/.venv/bin/python', '-m', 'deephaven_mcp.mcp_systems_server.main'],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    env=env,
    text=True
)

try:
    # 发送initialize请求
    init_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {
                "name": "test-client",
                "version": "1.0.0"
            }
        }
    }

    proc.stdin.write(json.dumps(init_request) + "\n")
    proc.stdin.flush()

    # 读取响应
    response_line = proc.stdout.readline()
    if response_line:
        response = json.loads(response_line)
        print(f"Initialize response: {response}")

        # 发送initialized通知
        initialized = {
            "jsonrpc": "2.0",
            "method": "notifications/initialized"
        }
        proc.stdin.write(json.dumps(initialized) + "\n")
        proc.stdin.flush()

        # 请求工具列表
        tools_request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list"
        }
        proc.stdin.write(json.dumps(tools_request) + "\n")
        proc.stdin.flush()

        # 读取工具列表响应
        tools_response_line = proc.stdout.readline()
        if tools_response_line:
            tools_response = json.loads(tools_response_line)
            print(f"Tools count: {len(tools_response.get('result', {}).get('tools', []))}")
            print("Local test PASSED!")
            sys.exit(0)

finally:
    proc.terminate()
    proc.wait(timeout=5)

print("Local test FAILED!")
sys.exit(1)