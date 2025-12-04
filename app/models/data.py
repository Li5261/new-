#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据模型定义 - 用于存储搜索结果
"""

from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from app import Base


class SearchData(Base):
    """搜索结果数据模型"""
    __tablename__ = 'search_data'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(255), nullable=False)
    summary = Column(Text, nullable=True)
    url = Column(String(500), nullable=True)
    cover_url = Column(String(500), nullable=True)
    keywords = Column(String(255), nullable=True)  # 搜索关键词
    source = Column(String(50), nullable=True)  # 数据来源
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f'<SearchData {self.title}>'
