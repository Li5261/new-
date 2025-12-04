#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
认证路由模块 - 处理登录和登出
"""

from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required
from app.models.user import User
from app import db_session

# 创建认证蓝图
auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """登录页面和处理逻辑"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # 验证用户输入
        if not username or not password:
            flash('请输入用户名和密码')
            return redirect(url_for('auth.login'))
        
        # 查询用户
        user = db_session.query(User).filter_by(username=username).first()
        
        # 验证用户和密码
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('main.dashboard'))
        else:
            flash('用户名或密码错误')
            return redirect(url_for('auth.login'))
    
    # GET请求返回登录页面
    return render_template('login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """登出功能"""
    logout_user()
    return redirect(url_for('auth.login'))
