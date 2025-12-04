#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能瞭望数据分析处理系统 - 应用初始化
"""

from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker, declarative_base
from flask_login import LoginManager
import os
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建SQLAlchemy基础组件
engine = None
db_session = None
Base = declarative_base()

# 创建登录管理器实例
login_manager = LoginManager()


def create_app():
    """创建Flask应用实例"""
    # 创建应用
    app = Flask(__name__)
    
    # 配置
    app.config['SECRET_KEY'] = os.urandom(24)
    app.config['DATABASE_URI'] = 'sqlite:///app.db'
    
    # 初始化数据库
    global engine, db_session
    engine = create_engine(app.config['DATABASE_URI'])
    db_session = scoped_session(sessionmaker(autocommit=False, autoflush=False, bind=engine))
    
    # 初始化登录管理器
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '请先登录'
    login_manager.login_message_category = 'info'
    
    # 注册蓝图
    from app.routes.auth import auth_bp
    from app.routes.main import main_bp
    from app.routes.data import data_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(data_bp)
    
    # 用户加载回调
    @login_manager.user_loader
    def load_user(user_id):
        from app.models.user import User
        return db_session.query(User).get(int(user_id))
    
    # 为了兼容，提供db.session的访问方式
    class DBSessionProxy:
        @property
        def session(self):
            return db_session
    
    db = DBSessionProxy()
    
    # 应用上下文结束时关闭数据库会话
    @app.teardown_appcontext
    def shutdown_session(exception=None):
        db_session.remove()
    
    return app

