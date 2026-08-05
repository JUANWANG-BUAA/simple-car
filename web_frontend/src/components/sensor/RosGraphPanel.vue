<template>
  <!-- 左侧：ROS图（节点和Topic树形结构） -->
  <div class="panel ros-graph-panel">
    <div class="panel-header">
      <h3>ROS计算图</h3>
      <div class="panel-tabs">
        <button class="tab-btn" :class="{ active: activeTab === 'nodes' }" @click="activeTab = 'nodes'">
          节点 ({{ sensorStore.rosNodes.length }})
        </button>
        <button class="tab-btn" :class="{ active: activeTab === 'topics' }" @click="activeTab = 'topics'">
          Topics ({{ sensorStore.rosTopics.length }})
        </button>
        <button class="tab-btn" :class="{ active: activeTab === 'processes' }" @click="activeTab = 'processes'">
          进程
        </button>
      </div>
    </div>

    <div class="panel-content">
      <!-- ROS节点树 -->
      <div v-if="activeTab === 'nodes'" class="ros-tree">
        <div v-if="sensorStore.rosNodes.length === 0" class="empty-state">
          <span class="empty-icon"><Icon name="sensors" size="lg" /></span>
          <span class="empty-text">暂无ROS节点</span>
          <span class="empty-hint">启动传感器后将自动发现节点</span>
        </div>
        <div v-else class="tree-list">
          <div v-for="node in sensorStore.rosNodes" :key="node.name" class="tree-item">
            <div
              class="tree-header"
              role="button"
              tabindex="0"
              @click="sensorStore.toggleNodeExpand(node.name)"
              @keydown.enter.prevent="sensorStore.toggleNodeExpand(node.name)"
              @keydown.space.prevent="sensorStore.toggleNodeExpand(node.name)"
              :class="{ expanded: sensorStore.isNodeExpanded(node.name) }"
            >
              <span class="tree-toggle">
                {{ sensorStore.isNodeExpanded(node.name) ? '▼' : '▶' }}
              </span>
              <span class="tree-icon"><Icon name="sensors" size="sm" /></span>
              <span class="tree-name" :title="node.name">{{ node.name }}</span>
              <span class="tree-badge" v-if="node.publishing.length">Pub:{{ node.publishing.length }}</span>
              <span class="tree-badge sub" v-if="node.subscribing.length">Sub:{{ node.subscribing.length }}</span>
            </div>

            <div v-if="sensorStore.isNodeExpanded(node.name)" class="tree-children">
              <!-- Publications -->
              <div v-if="node.publishing.length" class="tree-section">
                <div class="section-header">
                  <span class="section-icon">Pub</span>
                  <span>发布 ({{ node.publishing.length }})</span>
                </div>
                <div v-for="(topic, idx) in node.publishing" :key="'pub-' + idx" class="tree-leaf">
                  <span class="leaf-icon"><Icon name="sensors" size="sm" /></span>
                  <span class="leaf-name" :title="topic">{{ topic }}</span>
                </div>
              </div>

              <!-- Subscriptions -->
              <div v-if="node.subscribing.length" class="tree-section">
                <div class="section-header">
                  <span class="section-icon">Sub</span>
                  <span>订阅 ({{ node.subscribing.length }})</span>
                </div>
                <div v-for="(topic, idx) in node.subscribing" :key="'sub-' + idx" class="tree-leaf">
                  <span class="leaf-icon"><Icon name="sensors" size="sm" /></span>
                  <span class="leaf-name" :title="topic">{{ topic }}</span>
                </div>
              </div>

              <!-- Services -->
              <div v-if="node.services.length" class="tree-section">
                <div class="section-header">
                  <span class="section-icon"><Icon name="settings" size="sm" /></span>
                  <span>服务 ({{ node.services.length }})</span>
                </div>
                <div v-for="(srv, idx) in node.services" :key="'srv-' + idx" class="tree-leaf">
                  <span class="leaf-icon"><Icon name="settings" size="sm" /></span>
                  <span class="leaf-name" :title="srv">{{ srv }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- ROS Topics -->
      <div v-else-if="activeTab === 'topics'" class="ros-tree">
        <div v-if="sensorStore.rosTopics.length === 0" class="empty-state">
          <span class="empty-icon"><Icon name="sensors" size="lg" /></span>
          <span class="empty-text">暂无ROS Topics</span>
          <span class="empty-hint">启动传感器后将自动发现Topics</span>
        </div>
        <div v-else class="tree-list">
          <div v-for="topic in sensorStore.rosTopics" :key="topic.name" class="tree-item">
            <div
              class="tree-header"
              role="button"
              tabindex="0"
              @click="sensorStore.toggleTopicExpand(topic.name)"
              @keydown.enter.prevent="sensorStore.toggleTopicExpand(topic.name)"
              @keydown.space.prevent="sensorStore.toggleTopicExpand(topic.name)"
              :class="{ expanded: sensorStore.isTopicExpanded(topic.name) }"
            >
              <span class="tree-toggle">
                {{ sensorStore.isTopicExpanded(topic.name) ? '▼' : '▶' }}
              </span>
              <span class="tree-icon"><Icon name="sensors" size="sm" /></span>
              <span class="tree-name" :title="topic.name">{{ topic.name }}</span>
              <span class="tree-type" :title="topic.type">{{ formatTopicType(topic.type) }}</span>
            </div>

            <div v-if="sensorStore.isTopicExpanded(topic.name)" class="tree-children">
              <!-- Publishers -->
              <div v-if="topic.publishers.length" class="tree-section">
                <div class="section-header">
                  <span class="section-icon">Pub</span>
                  <span>发布者 ({{ topic.publishers.length }})</span>
                </div>
                <div v-for="(pub, idx) in topic.publishers" :key="'pub-' + idx" class="tree-leaf">
                  <span class="leaf-icon dot-green"></span>
                  <span class="leaf-name" :title="pub">{{ pub }}</span>
                </div>
              </div>

              <!-- Subscribers -->
              <div v-if="topic.subscribers.length" class="tree-section">
                <div class="section-header">
                  <span class="section-icon">Sub</span>
                  <span>订阅者 ({{ topic.subscribers.length }})</span>
                </div>
                <div v-for="(sub, idx) in topic.subscribers" :key="'sub-' + idx" class="tree-leaf">
                  <span class="leaf-icon dot-blue"></span>
                  <span class="leaf-name" :title="sub">{{ sub }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 进程列表（原节点面板内容） -->
      <div v-else class="process-list">
        <!-- roscore -->
        <div class="node-item roscore" :class="{ running: sensorStore.roscore.alive }">
          <div class="node-icon"><Icon name="sensors" size="md" /></div>
          <div class="node-info">
            <div class="node-name">roscore</div>
            <div class="node-detail">ROS Master</div>
          </div>
          <div class="node-process">
            <div v-if="sensorStore.roscore.alive" class="process-info">
              <span class="pid-badge" title="Process ID">PID: {{ sensorStore.roscore.pid }}</span>
              <span class="pgid-badge" title="Process Group ID">PGID: {{ sensorStore.roscore.pgid }}</span>
            </div>
            <span v-else class="status-badge stopped">已停止</span>
          </div>
          <div class="node-status" :class="{ alive: sensorStore.roscore.alive }">
            {{ sensorStore.roscore.alive ? '运行中' : '停止' }}
          </div>
        </div>

        <!-- 传感器节点 -->
        <div
          v-for="node in sensorNodes"
          :key="node.name"
          class="node-item"
          :class="{ running: node.status === 'running' }"
        >
          <div class="node-icon"><Icon name="sensors" size="md" /></div>
          <div class="node-info">
            <div class="node-name">{{ node.name }}</div>
            <div class="node-detail">{{ node.package }}</div>
          </div>
          <div class="node-process">
            <div v-if="node.process?.alive" class="process-info">
              <span class="pid-badge">PID: {{ node.process.pid }}</span>
              <span class="pgid-badge">PGID: {{ node.process.pgid }}</span>
            </div>
            <span v-else class="status-badge stopped">已停止</span>
          </div>
          <div class="node-status" :class="node.status">
            {{ statusText(node.status) }}
          </div>
        </div>

        <!-- 录制进程 -->
        <div class="node-item recorder" :class="{ running: sensorStore.recordProcess.alive }">
          <div class="node-icon"><Icon name="record" size="md" /></div>
          <div class="node-info">
            <div class="node-name">kitti_recorder</div>
            <div class="node-detail">数据录制</div>
          </div>
          <div class="node-process">
            <div v-if="sensorStore.recordProcess.alive" class="process-info">
              <span class="pid-badge">PID: {{ sensorStore.recordProcess.pid }}</span>
              <span class="pgid-badge">PGID: {{ sensorStore.recordProcess.pgid }}</span>
            </div>
            <span v-else class="status-badge stopped">空闲</span>
          </div>
          <div class="node-status" :class="{ alive: sensorStore.recordProcess.alive }">
            {{ sensorStore.recordProcess.alive ? '录制中' : '空闲' }}
          </div>
        </div>

        <!-- 回放进程 -->
        <div class="node-item replayer" :class="{ running: sensorStore.replayProcess.alive }">
          <div class="node-icon"><Icon name="play" size="md" /></div>
          <div class="node-info">
            <div class="node-name">rosbag_play</div>
            <div class="node-detail">数据回放</div>
          </div>
          <div class="node-process">
            <div v-if="sensorStore.replayProcess.alive" class="process-info">
              <span class="pid-badge">PID: {{ sensorStore.replayProcess.pid }}</span>
              <span class="pgid-badge">PGID: {{ sensorStore.replayProcess.pgid }}</span>
            </div>
            <span v-else class="status-badge stopped">空闲</span>
          </div>
          <div class="node-status" :class="{ alive: sensorStore.replayProcess.alive }">
            {{ sensorStore.replayProcess.alive ? '回放中' : '空闲' }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useSensorStore } from '../../stores/sensors'
import { Icon } from '../ui'
import type { SensorNodeInfo } from '@/types'

const sensorStore = useSensorStore()
const activeTab = ref<'nodes' | 'topics' | 'processes'>('nodes')

const sensorNodes = computed((): SensorNodeInfo[] => {
  return Object.values(sensorStore.nodes)
})

// 状态文本
function statusText(status: string): string {
  const texts: Record<string, string> = {
    stopped: '已停止',
    starting: '启动中',
    running: '运行中',
    error: '错误',
    simulation: '模拟中'
  }
  return texts[status] || status
}

// 格式化Topic类型（缩短显示）
function formatTopicType(type: string | null | undefined): string {
  if (!type) return 'unknown'
  const parts = type.split('/')
  return parts[parts.length - 1]
}
</script>

<style scoped lang="scss">
@use '../../styles/design-system.scss' as *;
@use '../../styles/mixins-v2.scss' as *;

/* 面板 */
.panel {
  @include panel-card;
}

.panel-header {
  @include panel-header;
}

.panel-tabs {
  display: flex;
  gap: var(--space-1);
  min-width: 0;
}

.tab-btn {
  padding: var(--space-1) 10px;
  border: none;
  border-radius: var(--radius-xs);
  font-size: var(--text-sm);
  font-weight: var(--weight-medium);
  cursor: pointer;
  background: transparent;
  color: var(--text-secondary);
  transition:
    background var(--duration-fast) ease,
    color var(--duration-fast) ease;

  &:hover {
    background: var(--bg-hover);
  }

  &.active {
    background: var(--accent);
    color: var(--text-inverse);
  }
}

.panel-content {
  @include panel-content;
}

/* ROS图面板 */
.ros-graph-panel {
  min-height: 440px;
}

/* ROS树形结构 */
.ros-tree {
  height: 100%;
  min-width: 0;
}

.tree-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  min-width: 0;
}

.tree-item {
  border-radius: var(--radius-xs);
  overflow: hidden;
  min-width: 0;
}

.tree-header {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: 10px var(--space-3);
  background: transparent;
  cursor: pointer;
  transition: background var(--duration-fast) ease;
  border-radius: var(--radius-xs);
  min-width: 0;

  &:hover {
    background: var(--separator);
  }

  &.expanded {
    background: var(--accent-blue-subtle);
    border-radius: var(--radius-xs) var(--radius-xs) 0 0;
  }
}

.tree-toggle {
  font-size: var(--text-xs);
  color: var(--text-quaternary);
  width: 16px;
  text-align: center;
}

.tree-icon {
  font-size: 16px;
}

.tree-name {
  flex: 1;
  font-size: var(--text-sm);
  font-weight: var(--weight-medium);
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-family: var(--font-mono);
}

.tree-badge {
  font-size: var(--text-xs);
  padding: 2px 6px;
  border-radius: var(--radius-sm);
  background: var(--accent-blue-subtle);
  color: var(--accent-blue);
  font-weight: var(--weight-medium);
  flex-shrink: 0;

  &.sub {
    background: var(--accent-subtle);
    color: var(--accent);
  }
}

.tree-type {
  font-size: var(--text-xs);
  padding: 2px 6px;
  border-radius: var(--radius-xs);
  background: var(--accent-blue-subtle);
  color: var(--accent-blue);
  font-family: var(--font-mono);
  max-width: 120px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex-shrink: 0;
}

.tree-children {
  padding: var(--space-2) var(--space-3) var(--space-3) 36px;
  background: transparent;
  border-radius: 0 0 var(--radius-xs) var(--radius-xs);
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  min-width: 0;
}

.tree-section {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.section-header {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  color: var(--text-secondary);
  padding: var(--space-1) 0;
  border-bottom: 1px solid var(--separator);
  margin-bottom: var(--space-1);
}

.section-icon {
  font-size: var(--text-xs);
}

.tree-leaf {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: var(--space-1) var(--space-2);
  font-size: var(--text-sm);
  color: var(--text-secondary);
  border-radius: var(--radius-xs);
  min-width: 0;

  &:hover {
    background: var(--bg-hover);
  }
}

.leaf-icon {
  font-size: var(--text-xs);
}

.leaf-name {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-family: var(--font-mono);
}

.dot-green {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--success);
}

.dot-blue {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--accent-blue);
}

/* 进程列表 */
.process-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.node-item {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-3);
  border-radius: var(--radius-xs);
  background: transparent;
  transition:
    background var(--duration-fast) ease,
    border-color var(--duration-fast) ease;

  &:last-child {
    margin-bottom: 0;
  }

  &.running {
    background: var(--success-subtle);
    border: 1px solid var(--separator);
  }
}

.node-icon {
  font-size: 20px;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--panel);
  border-radius: var(--radius-xs);
  box-shadow: var(--shadow-card);
}

.node-info {
  flex: 1;
  min-width: 0;
}

.node-name {
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  color: var(--text-primary);
}

.node-detail {
  font-size: var(--text-sm);
  color: var(--text-quaternary);
  margin-top: 2px;
}

.node-process {
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 0;
}

.process-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
  align-items: flex-end;
}

.pid-badge,
.pgid-badge {
  font-size: var(--text-xs);
  font-family: var(--font-mono);
  padding: 2px 6px;
  border-radius: var(--radius-xs);
  font-weight: var(--weight-medium);
}

.pid-badge {
  background: var(--accent-blue-subtle);
  color: var(--accent-blue);
}

.pgid-badge {
  background: var(--accent-blue-subtle);
  color: var(--accent-blue);
}

.status-badge {
  font-size: var(--text-sm);
  padding: var(--space-1) var(--space-2);
  border-radius: var(--radius-xs);
  font-weight: var(--weight-medium);

  &.stopped {
    background: var(--bg-tertiary);
    color: var(--text-tertiary);
  }
}

.node-status {
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  padding: var(--space-1) 10px;
  border-radius: var(--radius-sm);
  min-width: 56px;
  text-align: center;

  &.stopped {
    background: var(--bg-tertiary);
    color: var(--text-tertiary);
  }

  &.running,
  &.alive {
    background: var(--success-subtle);
    color: var(--success);
  }

  &.starting {
    background: var(--warning-subtle);
    color: var(--warning);
  }

  &.error {
    background: var(--danger-subtle);
    color: var(--danger);
  }
}

/* 空状态 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--space-12) var(--space-8);
  color: var(--text-quaternary);
}

.empty-icon {
  font-size: 48px;
  margin-bottom: var(--space-3);
}

.empty-text {
  font-size: var(--text-xs);
  font-weight: var(--weight-medium);
  margin-bottom: var(--space-1);
}

.empty-hint {
  font-size: var(--text-xs);
  opacity: 0.7;
}

@include mobile {
  .panel-header {
    padding: 10px var(--space-3);
    flex-wrap: wrap;
    align-items: flex-start;

    h3 {
      font-size: var(--text-sm);
    }
  }

  .panel-content {
    padding: 10px;
  }

  /* ROS图面板优化 */
  .ros-graph-panel {
    min-height: 300px;
  }

  .tab-btn {
    padding: 6px 10px;
    font-size: var(--text-xs);
    flex: 0 0 auto;
  }

  .panel-tabs {
    width: 100%;
    overflow-x: auto;
    overflow-y: hidden;
    padding-bottom: 2px;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: none;
  }

  .panel-tabs::-webkit-scrollbar {
    display: none;
  }

  .tree-header {
    padding: var(--space-3);
    min-height: 44px;
    flex-wrap: wrap;
  }

  .tree-icon {
    font-size: 18px;
  }

  .tree-name {
    font-size: var(--text-xs);
    flex: 1 1 calc(100% - 44px);
    min-width: 0;
  }

  .tree-toggle {
    font-size: var(--text-xs);
    width: 20px;
  }

  .tree-badge,
  .tree-type {
    font-size: var(--text-sm);
    padding: 3px var(--space-2);
    max-width: calc(100% - 40px);
  }

  .tree-children {
    padding: 10px var(--space-3) var(--space-3) var(--space-10);
  }

  .tree-leaf {
    padding: 6px 10px;
    font-size: var(--text-xs);
  }

  /* 进程列表优化 */
  .node-item {
    padding: 10px;
    gap: 10px;
    flex-wrap: wrap;
    align-items: flex-start;
  }

  .node-icon {
    width: 36px;
    height: 36px;
    font-size: 18px;
  }

  .node-name {
    font-size: var(--text-sm);
  }

  .node-detail {
    font-size: var(--text-sm);
  }

  .pid-badge,
  .pgid-badge {
    font-size: var(--text-xs);
  }

  .node-status {
    font-size: var(--text-sm);
    padding: var(--space-1) var(--space-2);
    min-width: 48px;
  }

  .node-process {
    margin-left: auto;
  }

  /* 空状态优化 */
  .empty-state {
    padding: var(--space-8) var(--space-5);
  }

  .empty-icon {
    font-size: 36px;
  }

  .empty-text {
    font-size: var(--text-sm);
  }
}

/* 小屏手机额外优化 */
@media (max-width: 480px) {
  .tree-badge,
  .tree-type {
    max-width: 100%;
  }

  .tree-header {
    padding: 10px;
  }

  .tree-children {
    padding: var(--space-2) 10px 10px var(--space-8);
  }
}
</style>
