#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用户模型定义
"""

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from werkzeug.security import generate_password_hash, check_password_hash
from app import Base


class User(Base):
    """用户模型"""
    # 表名
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(128), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Flask-Login所需的属性
    @property
    def is_active(self):
        """用户是否活跃"""
        return True  # 所有用户默认都是活跃的
    
    @property
    def is_authenticated(self):
        """用户是否已认证"""
        return True  # 登录的用户都是已认证的
    
    @property
    def is_anonymous(self):
        """用户是否是匿名用户"""
        return False  # 正常用户不是匿名的
    
    def get_id(self):
        """获取用户ID的字符串表示"""
        return str(self.id)
    
    def set_password(self, password):
        """设置密码（加密存储）"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'
