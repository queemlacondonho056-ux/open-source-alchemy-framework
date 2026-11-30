# Protocols

协议是公开契约，不是某个具体角色的实现。

- `events/event.schema.json`：事件输入/内部事件；
- `events/event-result.schema.json`：事件处理结果；
- `state/state.schema.json`：状态快照；
- `state/adapter-status.schema.json`：适配器类型化状态；
- `memory/memory.schema.json`：记忆记录；
- `wishes/wish.schema.json`：愿望记录；
- `expressions/expression.schema.json`：表达意图；
- `expressions/action.schema.json`：动作请求；
- `expressions/action-feedback.schema.json`：动作执行反馈；
- `expressions/speech.schema.json`：语音生成请求；
- `expressions/playback.schema.json`：音频播放状态；
- `expressions/viseme.schema.json`：口型同步事件；
- `expressions/capability.schema.json`：能力声明；
- `expressions/safety.schema.json`：安全策略。

## 兼容性

- 当前协议版本：`0.1`；
- 事件必须带 `event_id`，接收方应做幂等去重；
- 异步实现可以返回 accepted，但最终状态必须可查询；
- 未知字段默认拒绝，扩展字段放在 `metadata`；
- 新增字段必须先提升协议版本，并保留旧字段的读取兼容。
