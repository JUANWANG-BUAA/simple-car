#!/usr/bin/env python3
"""
极简日志系统 - 基于标准logging的封装

Usage:
    from simplelog import get_logger
    
    log = get_logger('car')
    log.info('Moving forward')
    log.debug(f'Speed: {speed}')
    
    # 控制级别
    log.set_level('DEBUG')  # DEBUG/INFO/WARNING/ERROR
"""
import logging
import sys
from typing import Optional

# 全局配置
_level = logging.INFO
_module_levels = {}


def _setup_logger(name: str) -> logging.Logger:
    """创建并配置logger"""
    logger = logging.getLogger(name)
    
    # 避免重复配置
    if logger.handlers:
        return logger
    
    logger.setLevel(_level)
    
    # 控制台输出
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(_module_levels.get(name, _level))
    
    # 简洁格式: 14:32:05.123 [car] INFO: message
    formatter = logging.Formatter(
        '%(asctime)s [%(name)s] %(levelname)s: %(message)s',
        datefmt='%H:%M:%S'
    )
    handler.setFormatter(formatter)
    
    logger.addHandler(handler)
    logger.propagate = False
    
    return logger


def get_logger(module: str) -> logging.Logger:
    """获取模块logger
    
    Args:
        module: 模块名 'car'/'gimbal'/'lift'/'orchestrator'/...
    
    Returns:
        配置好的logger实例
    """
    name = f'SimpleCar.{module}'
    return _setup_logger(name)


def set_level(level: str, module: Optional[str] = None):
    """设置日志级别
    
    Args:
        level: 'DEBUG'/'INFO'/'WARNING'/'ERROR'
        module: 指定模块，None则设置全局
    """
    global _level
    
    level_num = getattr(logging, level.upper(), logging.INFO)
    
    if module:
        _module_levels[f'SimpleCar.{module}'] = level_num
        # 更新已有logger
        logger = logging.getLogger(f'SimpleCar.{module}')
        logger.setLevel(level_num)
        for handler in logger.handlers:
            handler.setLevel(level_num)
    else:
        _level = level_num
        # 更新所有logger
        for name in ['car', 'gimbal', 'lift', 'orchestrator']:
            logger = logging.getLogger(f'SimpleCar.{name}')
            logger.setLevel(level_num)
            for handler in logger.handlers:
                handler.setLevel(level_num)


def set_quiet():
    """静默模式 - 只显示WARNING及以上"""
    set_level('WARNING')


def set_verbose():
    """详细模式 - 显示所有DEBUG信息"""
    set_level('DEBUG')


# 快捷函数（用于简单场景）
def info(msg: str, module: str = 'app'):
    """输出INFO级别日志"""
    get_logger(module).info(msg)


def debug(msg: str, module: str = 'app'):
    """输出DEBUG级别日志"""
    get_logger(module).debug(msg)


def warning(msg: str, module: str = 'app'):
    """输出WARNING级别日志"""
    get_logger(module).warning(msg)


def error(msg: str, module: str = 'app'):
    """输出ERROR级别日志"""
    get_logger(module).error(msg)


if __name__ == '__main__':
    # 测试
    print("=== 测试日志系统 ===")
    
    car = get_logger('car')
    gimbal = get_logger('gimbal')
    
    car.info('Moving forward at 0.5m/s')
    car.debug('Debug: steering angle = 15°')
    gimbal.info('Pitch moving to 22°')
    gimbal.warning('接近限位')
    
    print("\n=== 设置DEBUG级别 ===")
    set_level('DEBUG', 'car')
    car.debug('现在能看到debug了')
    gimbal.debug('gimbal还是看不到')
