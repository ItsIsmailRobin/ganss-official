# AI 灯效生成指南

适用场景: 本文档作为 AI 模型生成键盘灯光效果的纯 Canvas 2D 命令式预设代码的唯一指导规范。

## 核心红线（绝对禁止）

1. **零注释要求**：生成的 JavaScript 代码中**禁止出现任何形式的注释**（包括 `//`、`/* */`、JSDoc `/** */`）。代码必须是纯净、无注释的生产环境逻辑代码。
2. **纯 JS 环境**：严格禁止混入任何 TypeScript 语法（如类型断言、接口、冒号类型声明等）。
3. **封闭作用域**：禁止在预设对象外部定义任何全局变量、全局常量或工具函数。所有辅助类、缓动函数、常量配置必须完全声明在 `initialize` 或 `render` 内部。

## 接口定义

生成的 JavaScript 预设对象必须严格遵循以下接口定义：

```javascript
{
  id: 'aurora-borealis',
  name: '极光之夜',
  icon: '🌌',
  description: '如夜空中交织流动的北极光',
  params: [
    { key: 'speed', name: '流速', type: 'slider', min: 1, max: 10, step: 1, default: 4 }
  ],
  initialize(ctx, params) { return {} },
  render(ctx, state, frame, params) {
    const c2d = ctx.canvas2d, W = ctx.width, H = ctx.height
    const t = frame.elapsedTime * 0.0005 * (params.speed ?? 4)
    const grad = c2d.createRadialGradient(W * 0.5 + Math.sin(t) * W * 0.3, H * 0.5, 10, W * 0.5, H * 0.5, W * 0.8)
    grad.addColorStop(0, 'hsl(' + ((t * 40) % 360) + ', 100%, 50%)')
    grad.addColorStop(0.5, 'hsl(' + ((t * 40 + 120) % 360) + ', 100%, 40%)')
    grad.addColorStop(1, '#000000')
    c2d.fillStyle = grad
    c2d.fillRect(0, 0, W, H)
  },
  shutdown(ctx, state) {}
}
```

---

## 生命周期触发时机

| 方法                                | 触发时机             | 说明                                                                                  |
| ----------------------------------- | -------------------- | ------------------------------------------------------------------------------------- |
| `initialize(ctx, params)`           | 动画启动时（仅一次） | 准备动画所需状态对象（持久状态、粒子数组等），返回值将作为 `state` 传递给后续生命周期 |
| `render(ctx, state, frame, params)` | 每帧触发（约 60fps） | 渲染主循环                                                                            |
| `shutdown(ctx, state)`              | 切换或停止动画时     | 资源清理函数                                                                          |

---

## 上下文与帧数据规范

### 1. `ctx` 渲染上下文

- `ctx.width` / `ctx.height`：画布动态宽高，**严格禁止硬编码固定数值**。
- `ctx.canvas2d`：原生 `CanvasRenderingContext2D` 对象。系统每帧在调用 `render()` 前会**自动执行清屏**，无需且禁止手动重复清空。禁止调用任何外部图层 API。

### 2. `frame` 帧上下文数据

- `frame.deltaTime`：距上一帧的时间差（单位：毫秒），用于平滑动画速度。
- `frame.elapsedTime`：从该预设启动至今的总计过去时间（单位：毫秒），用于控制正弦波（`Math.sin`）、色彩循环等周期性物理逻辑。

---

## 参数系统与环境应用

### 1. 参数类型支持定义

预设配置支持以下四种核心参数类型，应根据效果需求组合使用：

| 类型     | 说明                                                 | 必填字段                                      |
| -------- | ---------------------------------------------------- | --------------------------------------------- |
| `slider` | 连续数值滑块                                         | `min`、`max`、`step`、`default`               |
| `color`  | 颜色选择器，返回十六进制颜色字符串（如 `'#ff0000'`） | `default`                                     |
| `select` | 下拉单选框，用于切换模式或形状                       | `options`（含 `label` 与 `value`）、`default` |
| `switch` | 布尔开关，返回 `true` 或 `false`                     | `default`                                     |

### 2. 环境控制规范

+ **鲁棒回退：** 从 params 提取任何参数时，必须使用空值合并运算符（??）提供安全回退。例如：const speed = params.speed ?? 5。
+ **背景色应用：** 若定义了 params.bgColor，须在 render() 首行优先读取。非纯黑（#000000）时，首先执行 c2d.fillRect(0, 0, W, H) 覆盖底色。
+ **亮度映射：** 若定义了 params.brightness（范围 0-100），在核心绘制前必须将其转换为 0-1 系数：const alphaFactor = (params.brightness ?? 100) / 100，并实时缩放 HSL 的 Lightness 或颜色的 Alpha 通道。

---

## 性能红线与规范替代方案

1. **禁止在循环内对每个独立元素执行 `stroke()` / `fill()` 并伴随 `shadowBlur`**
   `shadowBlur` 触发的软件模糊极度消耗 CPU，在粒子循环中每帧触发数十次会导致帧率雪崩。可采用"宽线半透明外晕 + 细线高亮核心"的双层线段绘制法模拟物理发光。

2. **禁止无上限限制的粒子暴涨**
   粒子数组必须在执行 `push` 前进行截流检测，总长度通常控制在 200 以内（最大绝不超过 300）。

3. **禁止单帧步长 `deltaTime` 裸奔**
   必须对单帧步长执行上限拦截，防止卡顿恢复后导致的逻辑暴风雨：

```javascript
const safeDt = Math.min(frame.deltaTime, 50)
```

4. **禁止在 `render()` 中高频生成重量级临时对象**
   禁止在每帧循环内调用 `getImageData` 或 `putImageData`。任何渐变色对象（`createLinearGradient`）若参数固定，必须在 `initialize` 内创建好并缓存至 `state` 中复用。

## 静态属性约束

+ **id：** 必须使用小写短横线命名法（kebab-case），如 'neon-wave'。
+ **name：** 必须精简，字数严格控制在 8 个字符以内（如：'极光之夜'）。
+ **icon：** 必须使用单个与主题强相关的 Emoji 表情。
