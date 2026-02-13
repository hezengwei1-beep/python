# 技术路线图 React 组件

这是一个用于展示糖尿病肾病预测模型技术路线图的 React 组件。

## 文件说明

- `DKDTechnicalFlowchart.jsx` - React 组件源代码（JSX 格式）
- `index.html` - 可直接在浏览器中打开的 HTML 文件（使用 CDN 加载 React）

## 使用方法

### 方法一：直接打开 HTML 文件

1. 双击打开 `index.html` 文件
2. 在浏览器中查看技术路线图

### 方法二：在 React 项目中使用

1. 将 `DKDTechnicalFlowchart.jsx` 复制到你的 React 项目中
2. 确保安装了必要的依赖：
   ```bash
   npm install react lucide-react
   ```
3. 在需要使用的组件中导入：
   ```jsx
   import DKDTechnicalFlowchart from './DKDTechnicalFlowchart';
   
   function App() {
     return <DKDTechnicalFlowchart />;
   }
   ```

### 方法三：使用 Tailwind CSS

如果项目中使用 Tailwind CSS，确保已正确配置。组件使用了以下 Tailwind 类：
- 渐变背景
- 响应式布局
- 动画效果
- 阴影和边框

## 功能特点

- ✨ 现代化的 UI 设计
- 📱 响应式布局
- 🎨 渐变色主题
- 🔄 动画效果
- 📊 5 个主要阶段展示
- 🎯 高亮显示重要步骤

## 技术栈

- React 18
- Tailwind CSS
- Lucide React (图标库)
