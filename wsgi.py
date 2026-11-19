"""WSGI 入口：供 gunicorn / uWSGI 等服务器加载。

用法：
    gunicorn --workers 2 --threads 4 --bind 0.0.0.0:8000 wsgi:app
"""
from app import create_app

app = create_app()
