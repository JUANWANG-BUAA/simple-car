#!/usr/bin/env python3
"""传感器管理器CLI入口"""

from sensor_manager_module import manager

HELP = """传感器管理器 CLI
命令:
  start             - 启动传感器发布
  start+rec         - 启动传感器(含kitti_recorder)
  stop              - 停止所有传感器
  status            - 查看状态
  topics [node]     - 查看topic列表
  hz <topic>        - 查看topic频率
  info <topic>      - 查看topic详情
  record [name]     - 开始录制
  stop_record       - 停止录制
  replay [file]     - 回放(自动用最新)
  stop_replay       - 停止回放
  kill              - 强制停止所有
  help              - 显示此帮助"""

if __name__ == "__main__":
    import sys

    args = sys.argv[1:]

    if not args or args[0] == "help":
        print(HELP)
    elif args[0] == "start":
        manager.start(include_recorder=False)
        print("传感器已启动(不录制)")
    elif args[0] == "start+rec":
        manager.start(include_recorder=True)
        print("传感器已启动(含录制)")
    elif args[0] == "stop":
        manager.stop()
        print("已停止")
    elif args[0] == "status":
        s = manager.status()
        print(f"roscore: {'✓' if s['roscore'] else '✗'}")
        for n, v in s["nodes"].items():
            print(f"  {n}: {'✓' if v else '✗'}")
        print(f"录制: {'✓' if s['recording'] else '✗'}")
        print(f"回放: {'✓' if s['replaying'] else '✗'}")
        if s["bag_files"]:
            print(f"最近bag: {s['bag_files'][-1]}")
    elif args[0] == "topics":
        node = args[1] if len(args) > 1 else None
        for t in manager.topics(node):
            print(t)
    elif args[0] == "hz" and len(args) > 1:
        print(f"{args[1]}: {manager.hz(args[1]):.2f} Hz")
    elif args[0] == "info" and len(args) > 1:
        i = manager.info(args[1])
        print(f"Type: {i['type']}")
        if i["publishers"]:
            print(f"Publishers: {i['publishers']}")
        if i["subscribers"]:
            print(f"Subscribers: {i['subscribers']}")
    elif args[0] == "record":
        name = args[1] if len(args) > 1 else None
        manager.record(name=name)
        print("开始录制")
    elif args[0] == "stop_record":
        manager.stop_record()
        print("停止录制")
    elif args[0] == "replay":
        f = args[1] if len(args) > 1 else None
        manager.replay(f)
        print(f"回放: {f or '最新'}")
    elif args[0] == "stop_replay":
        manager.stop_replay()
        print("停止回放")
    elif args[0] == "kill":
        manager.kill_all()
        print("已强制停止所有")
    else:
        print(HELP)
