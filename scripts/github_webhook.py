#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
GitHub Webhook 接收器 - 转发通知到 Telegram
"""

import os
import sys
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
import requests

# 从环境变量读取配置
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', '')

class WebhookHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        # 读取请求体
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        payload = json.loads(post_data.decode('utf-8'))
        
        # 解析 GitHub 事件
        event = self.headers.get('X-GitHub-Event', 'unknown')
        message = format_github_event(event, payload)
        
        # 发送到 Telegram
        if TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID:
            send_to_telegram(message)
        
        # 响应
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'OK')
    
    def log_message(self, format, *args):
        print(f"[Webhook] {args[0]}")

def format_github_event(event, payload):
    """格式化 GitHub 事件为消息"""
    repo = payload.get('repository', {}).get('full_name', 'unknown')
    
    if event == 'push':
        commits = payload.get('commits', [])
        commit_messages = '\n'.join([f"- {c['message']}" for c in commits[:3]])
        return f"""
🔔 **GitHub Push 通知**

📦 仓库：{repo}
👤 推送者：{payload.get('pusher', {}).get('name', 'unknown')}
📝 提交：
{commit_messages}
🔗 查看：{payload.get('compare', 'N/A')}
"""
    
    elif event == 'issues':
        action = payload.get('action', 'unknown')
        issue = payload.get('issue', {})
        return f"""
🔔 **GitHub Issue 通知**

📦 仓库：{repo}
📌 动作：{action}
📝 标题：{issue.get('title', 'N/A')}
👤 创建者：{issue.get('user', {}).get('login', 'unknown')}
🔗 查看：{issue.get('html_url', 'N/A')}
"""
    
    elif event == 'pull_request':
        action = payload.get('action', 'unknown')
        pr = payload.get('pull_request', {})
        return f"""
🔔 **GitHub PR 通知**

📦 仓库：{repo}
📌 动作：{action}
📝 标题：{pr.get('title', 'N/A')}
👤 创建者：{pr.get('user', {}).get('login', 'unknown')}
🔗 查看：{pr.get('html_url', 'N/A')}
"""
    
    elif event == 'workflow_run':
        workflow = payload.get('workflow_run', {})
        status = workflow.get('conclusion', 'unknown')
        emoji = '✅' if status == 'success' else '❌'
        return f"""
{emoji} **GitHub Actions 通知**

📦 仓库：{repo}
🔄 工作流：{workflow.get('name', 'N/A')}
📊 状态：{status}
🔗 查看：{workflow.get('html_url', 'N/A')}
"""
    
    else:
        return f"🔔 GitHub 事件：{event}\n仓库：{repo}"

def send_to_telegram(message):
    """发送消息到 Telegram"""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    data = {
        'chat_id': TELEGRAM_CHAT_ID,
        'text': message.strip(),
        'parse_mode': 'Markdown'
    }
    try:
        response = requests.post(url, json=data, timeout=10)
        if response.status_code == 200:
            print("[Telegram] 消息发送成功")
        else:
            print(f"[Telegram] 发送失败：{response.text}")
    except Exception as e:
        print(f"[Telegram] 错误：{e}")

if __name__ == '__main__':
    port = int(os.getenv('PORT', 8080))
    print(f"🚀 Webhook 服务器启动在端口 {port}")
    server = HTTPServer(('0.0.0.0', port), WebhookHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 服务器已停止")
        server.shutdown()
