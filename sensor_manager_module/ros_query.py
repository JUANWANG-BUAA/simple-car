#!/usr/bin/env python3
"""
ROS 节点和 Topic 查询模块
"""
import subprocess
from typing import List, Dict, Optional
from .utils import _log_warning


class RosQueryManager:
    """ROS 查询管理器"""
    
    def __init__(self, ros_path: str):
        self.ros_path = ros_path
    
    def query_ros_nodes(self) -> List[Dict]:
        """查询ROS节点列表和详细信息"""
        try:
            # 获取节点列表
            result = subprocess.run(
                ["bash", "-c", f"source {self.ros_path} && rosnode list"],
                capture_output=True, text=True, timeout=5
            )
            
            if result.returncode != 0:
                return []
            
            node_names = [n.strip() for n in result.stdout.strip().split('\n') if n.strip()]
            
            nodes = []
            for node_name in node_names:
                node_info = self._get_node_info(node_name)
                if node_info:
                    nodes.append(node_info)
            
            return nodes
                
        except (subprocess.TimeoutExpired, Exception) as e:
            _log_warning(f"Failed to query ROS nodes: {e}")
            return []
    
    def _get_node_info(self, node_name: str) -> Optional[Dict]:
        """获取单个节点的详细信息"""
        try:
            # 获取节点信息
            result = subprocess.run(
                ["bash", "-c", f"source {self.ros_path} && rosnode info {node_name}"],
                capture_output=True, text=True, timeout=3
            )
            
            if result.returncode != 0:
                return None
            
            info_text = result.stdout
            
            # 解析发布的topics
            publishing = []
            subscribing = []
            services = []
            
            current_section = None
            for line in info_text.split('\n'):
                line = line.strip()
                if line.startswith('Publications:'):
                    current_section = 'pub'
                elif line.startswith('Subscriptions:'):
                    current_section = 'sub'
                elif line.startswith('Services:'):
                    current_section = 'srv'
                elif line.startswith('*'):
                    # Topic/Service条目
                    item = line[1:].strip()
                    if current_section == 'pub':
                        publishing.append(item)
                    elif current_section == 'sub':
                        subscribing.append(item)
                    elif current_section == 'srv':
                        services.append(item)
            
            return {
                'name': node_name,
                'publishing': publishing,
                'subscribing': subscribing,
                'services': services,
                'alive': True
            }
            
        except (subprocess.TimeoutExpired, Exception):
            return None
    
    def query_ros_topics(self) -> List[Dict]:
        """查询ROS Topic列表和详细信息"""
        try:
            # 获取Topic列表
            result = subprocess.run(
                ["bash", "-c", f"source {self.ros_path} && rostopic list"],
                capture_output=True, text=True, timeout=5
            )
            
            if result.returncode != 0:
                return []
            
            topic_names = [t.strip() for t in result.stdout.strip().split('\n') if t.strip()]
            
            topics = []
            for topic_name in topic_names[:20]:  # 限制数量避免太慢
                topic_info = self._get_topic_info(topic_name)
                if topic_info:
                    topics.append(topic_info)
            
            return topics
                
        except (subprocess.TimeoutExpired, Exception) as e:
            _log_warning(f"Failed to query ROS topics: {e}")
            return []
    
    def _get_topic_info(self, topic_name: str) -> Optional[Dict]:
        """获取单个Topic的详细信息"""
        try:
            # 获取Topic类型
            result = subprocess.run(
                ["bash", "-c", f"source {self.ros_path} && rostopic type {topic_name}"],
                capture_output=True, text=True, timeout=2
            )
            
            msg_type = result.stdout.strip() if result.returncode == 0 else 'unknown'
            
            # 获取发布者和订阅者
            result2 = subprocess.run(
                ["bash", "-c", f"source {self.ros_path} && rostopic info {topic_name}"],
                capture_output=True, text=True, timeout=2
            )
            
            publishers = []
            subscribers = []
            
            if result2.returncode == 0:
                info_text = result2.stdout
                current_section = None
                for line in info_text.split('\n'):
                    line = line.strip()
                    if line.startswith('Publishers:'):
                        current_section = 'pub'
                    elif line.startswith('Subscribers:'):
                        current_section = 'sub'
                    elif line.startswith('*'):
                        item = line[1:].strip()
                        if current_section == 'pub':
                            publishers.append(item)
                        elif current_section == 'sub':
                            subscribers.append(item)
            
            return {
                'name': topic_name,
                'type': msg_type,
                'publishers': publishers,
                'subscribers': subscribers
            }
            
        except (subprocess.TimeoutExpired, Exception):
            return None
