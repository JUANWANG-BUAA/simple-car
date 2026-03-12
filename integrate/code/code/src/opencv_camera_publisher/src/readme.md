

gst-launch-1.0 -vv -e v412src device="/dev/video0" !video/x-raw  rawvideoparse format=uyvy width=1920,height=1080,framerate=30/1 ! nvvidconv !video/x-raw(memory:NVMM),format=NV12'!nvv412h264enc bitrate=8080000 maxperf-enable=1 preset-leve1-1 insert-sps-pps-1 iframeinterval-20 !video/x-h264,stream-format-byte-stream’! h264parse ! mp4mux 



640*512
