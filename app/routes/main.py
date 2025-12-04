#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主页面路由模块 - 处理仪表盘和主页
"""

from flask import Blueprint, render_template, redirect, url_for, request, session
from flask_login import login_required, current_user
import os
import sys
import logging

# 配置日志
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 创建主页面蓝图
main_bp = Blueprint('main', __name__)

# 添加codedemo目录到Python路径，以便导入爬虫模块
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'codedemo'))


@main_bp.route('/')
def index():
    """首页重定向到登录页"""
    return redirect(url_for('auth.login'))


@main_bp.route('/dashboard')
@login_required
def dashboard():
    """用户仪表盘"""
    return render_template('dashboard.html', user=current_user)


@main_bp.route('/search', methods=['POST'])
@login_required
def search():
    """处理搜索请求，同时调用百度爬虫和雅安市人民政府网站爬虫"""
    keyword = request.form.get('keyword')
    save_to_db = request.form.get('save_to_db') == 'on'  # 检查是否需要保存到数据库
    
    if not keyword:
        return render_template('dashboard.html', user=current_user, error='请输入搜索关键词')
    
    try:
        # 导入爬虫模块
        from baidu_spider import BaiduSpider
        from yaan_gov_spider import YaanGovSpider
        
        # 创建爬虫实例
        baidu_spider = BaiduSpider()
        yaan_spider = YaanGovSpider()
        
        # 执行百度搜索
        logger.info(f"开始百度搜索关键词: {keyword}")
        baidu_results = baidu_spider.search(keyword)
        logger.info(f"百度搜索完成，获取到 {len(baidu_results)} 条结果")
        
        # 执行雅安市人民政府网站搜索
        logger.info(f"开始雅安市人民政府网站搜索关键词: {keyword}")
        yaan_results = yaan_spider.search(keyword)
        logger.info(f"雅安市人民政府网站搜索完成，获取到 {len(yaan_results)} 条结果")
        
        # 整合搜索结果
        search_results = _merge_search_results(baidu_results, yaan_results)
        
        # 将搜索结果存储在session中，以便稍后可以保存到数据库
        session['search_results'] = search_results
        
        # 如果需要保存到数据库
        if save_to_db and search_results:
            # 导入数据库相关模块
            from app.models.data import SearchData
            from app import db_session
            
            try:
                # 批量保存数据
                saved_count = 0
                for result in search_results:
                    # 检查是否已存在相同的记录
                    existing = db_session.query(SearchData).filter_by(url=result['url']).first()
                    if not existing:
                        # 创建新的搜索数据记录
                        data = SearchData(
                            title=result['title'],
                            summary=result['summary'],
                            url=result['url'],
                            cover_url=result.get('cover_url', '') or '',
                            keywords=result.get('keywords', keyword),
                            source='百度' if result.get('source') == 'baidu' else '雅安市人民政府网站'
                        )
                        db_session.add(data)
                        saved_count += 1
                
                # 提交到数据库
                db_session.commit()
                message = f'成功保存 {saved_count} 条数据到数据库'
            except Exception as db_error:
                db_session.rollback()
                message = f'保存到数据库失败: {str(db_error)}'
        else:
            message = None
        
        return render_template('dashboard.html', user=current_user, search_results=search_results, 
                             keyword=keyword, message=message, 
                             baidu_count=len(baidu_results), yaan_count=len(yaan_results))
    except Exception as e:
        logger.error(f"搜索过程中发生错误: {str(e)}", exc_info=True)
        return render_template('dashboard.html', user=current_user, error=f'搜索过程中发生错误: {str(e)}')

def _merge_search_results(baidu_results, yaan_results):
    """
    合并并处理来自不同爬虫的搜索结果
    
    Args:
        baidu_results: 百度爬虫的结果列表
        yaan_results: 雅安市人民政府网站爬虫的结果列表
        
    Returns:
        list: 合并后的搜索结果列表
    """
    # 为每个结果添加来源标识
    for result in baidu_results:
        result['source'] = 'baidu'
    
    for result in yaan_results:
        result['source'] = 'yaan_gov'
        # 确保结果包含所有必要字段
        if 'cover_url' not in result:
            result['cover_url'] = '无封面'
    
    # 合并结果列表
    merged_results = baidu_results + yaan_results
    
    # 去重处理 - 基于URL去重
    seen_urls = set()
    unique_results = []
    
    for result in merged_results:
        url = result.get('url', '')
        if url and url not in seen_urls:
            seen_urls.add(url)
            unique_results.append(result)
    
    # 按标题长度和相关性排序
    unique_results.sort(key=lambda x: (len(x.get('title', '')), x.get('source') == 'yaan_gov'), reverse=True)
    
    logger.info(f"合并并去重后，总共获取到 {len(unique_results)} 条搜索结果")
    
    return unique_results
