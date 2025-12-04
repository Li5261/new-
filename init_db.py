#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
初始化数据库脚本 - 创建默认管理员账户
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from werkzeug.security import generate_password_hash
import os

# 导入模型（使用应用中的模型，确保一致性）
from app import Base
from app.models.user import User
from app.models.data import SearchData

# 数据库路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_URL = 'sqlite:///' + os.path.join(BASE_DIR, 'app.db')

# 创建引擎和会话
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)

def init_database():
    """
    初始化数据库 - 创建表并添加默认管理员账户
    """
    # 创建所有表
    Base.metadata.create_all(engine)
    
    # 创建会话
    session = Session()
    
    try:
        # 检查是否已存在管理员账户
        admin = session.query(User).filter_by(username='admin').first()
        
        if not admin:
            # 创建默认管理员账户
            admin = User(username='admin')
            admin.set_password('admin888')
            session.add(admin)
            session.commit()
            print("成功创建默认管理员账户:")
            print("用户名: admin")
            print("密码: admin888")
        else:
            print("管理员账户已存在")
    except Exception as e:
        session.rollback()
        print(f"初始化数据库时发生错误: {str(e)}")
    finally:
        session.close()

if __name__ == '__main__':
    init_database()
