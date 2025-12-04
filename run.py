# -*- coding: utf-8 -*-
"""
智能瞭望数据分析处理系统 - 应用启动入口
"""
import os
from app import create_app

# 创建应用实例
app = create_app()

if __name__ == '__main__':
    # 启动应用
    # 在生产环境中，请使用专业的WSGI服务器（如gunicorn）
    # 并设置debug=False
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)