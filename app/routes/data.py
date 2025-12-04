#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据管理路由
"""
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import login_required, current_user
from app.models.data import SearchData
from app import db_session
import json

# 创建数据管理蓝图
data_bp = Blueprint('data', __name__)

@data_bp.route('/save_all', methods=['POST'])
@login_required
def save_all():
    """
    批量保存搜索结果到数据库
    """
    # 从会话中获取搜索结果
    search_results = session.get('search_results', [])
    
    if not search_results:
        flash('没有可保存的数据', 'warning')
        return redirect(url_for('main.dashboard'))
    
    try:
        # 批量保存数据
        saved_count = 0
        for result in search_results:
            # 检查是否已存在相同URL的数据
            existing = db_session.query(SearchData).filter_by(url=result.get('url')).first()
            if not existing:
                new_data = SearchData(
                    title=result.get('title', ''),
                    summary=result.get('summary', ''),
                    url=result.get('url', ''),
                    cover_url=result.get('cover_url', ''),
                    keywords=result.get('keywords', '')
                )
                db_session.add(new_data)
                saved_count += 1
        
        db_session.commit()
        flash(f'成功保存 {saved_count} 条数据到数据库', 'success')
    except Exception as e:
        db_session.rollback()
        flash(f'保存数据失败: {str(e)}', 'error')
    
    return redirect(url_for('main.dashboard'))

@data_bp.route('/list_data', methods=['GET'])
@login_required
def list_data():
    """
    列出所有保存的数据，支持关键词和日期筛选
    """
    # 获取查询参数
    keyword = request.args.get('keyword', '').strip()
    date_filter = request.args.get('date_filter', '')
    
    # 构建查询
    query = db_session.query(SearchData).order_by(SearchData.created_at.desc())
    
    # 关键词筛选
    if keyword:
        query = query.filter(
            (SearchData.title.like(f'%{keyword}%')) | 
            (SearchData.summary.like(f'%{keyword}%')) | 
            (SearchData.keywords.like(f'%{keyword}%'))
        )
    
    # 日期筛选
    if date_filter:
        # 解析日期
        try:
            filter_date = datetime.strptime(date_filter, '%Y-%m-%d')
            query = query.filter(SearchData.created_at >= filter_date)
        except ValueError:
            flash('日期格式不正确，请使用YYYY-MM-DD格式', 'warning')
    
    # 分页查询
    page = request.args.get('page', 1, type=int)
    per_page = 20
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    data_list = pagination.items
    
    return render_template(
        'data_list.html', 
        data_list=data_list,
        pagination=pagination,
        keyword=keyword,
        date_filter=date_filter
    )

@data_bp.route('/delete_data/<int:data_id>', methods=['POST'])
@login_required
def delete_data(data_id):
    """
    删除单条数据
    """
    try:
        data = db_session.query(SearchData).get(data_id)
        if not data:
            flash('数据不存在', 'error')
            return redirect(url_for('data.list_data'))
        db_session.delete(data)
        db_session.commit()
        flash('数据删除成功', 'success')
    except Exception as e:
        db_session.rollback()
        flash(f'删除失败: {str(e)}', 'error')
    
    return redirect(url_for('data.list_data'))

@data_bp.route('/view_data/<int:data_id>', methods=['GET'])
@login_required
def view_data(data_id):
    """
    查看单条数据的详细信息
    """
    try:
        # 查找数据
        data = db_session.query(SearchData).get(data_id)
        if not data:
            flash('数据不存在', 'error')
            return redirect(url_for('data.list_data'))
        
        return render_template('view_data.html', data=data)
        
    except Exception as e:
        flash(f'查看数据失败: {str(e)}', 'error')
        return redirect(url_for('data.list_data'))
