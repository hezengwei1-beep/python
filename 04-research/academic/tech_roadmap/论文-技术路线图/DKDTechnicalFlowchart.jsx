import React from 'react';
import { ArrowDown, Database, Filter, Layers, BarChart3, Eye, CheckCircle } from 'lucide-react';

export default function DKDTechnicalFlowchart() {
  const phases = [
    {
      title: "数据处理阶段",
      icon: Database,
      color: "from-blue-500 to-blue-600",
      steps: [
        { label: "NHANES 2017-2018数据获取", detail: "美国国家健康与营养调查数据库" },
        { label: "纳排标准筛选", detail: "年龄≥18岁、确诊糖尿病患者" },
        { label: "数据清洗", detail: "缺失值处理、离群值检测" },
        { label: "结局变量定义", detail: "DKD判定: eGFR<60 ml/min 或 UACR≥30 mg/g" }
      ]
    },
    {
      title: "特征选择阶段",
      icon: Filter,
      color: "from-purple-500 to-purple-600",
      steps: [
        { label: "LASSO回归特征筛选", detail: "L1正则化降维，避免过拟合" },
        { label: "10折交叉验证", detail: "选择最优正则化系数λ" },
        { label: "临床意义复核", detail: "结合文献保留重要风险因素" }
      ]
    },
    {
      title: "模型构建阶段",
      icon: Layers,
      color: "from-emerald-500 to-emerald-600",
      steps: [
        { 
          label: "9种机器学习算法", 
          detail: "Logistic回归、随机森林、XGBoost、LightGBM、AdaBoost、高斯朴素贝叶斯、KNN、SVM、MLP",
          highlight: true 
        },
        { label: "数据集划分", detail: "训练集70% / 测试集30%" },
        { label: "模型训练与调优", detail: "10折交叉验证优化超参数" }
      ]
    },
    {
      title: "模型评估与解释",
      icon: BarChart3,
      color: "from-orange-500 to-orange-600",
      steps: [
        { label: "性能评估指标", detail: "AUC、准确度、灵敏度、特异度、F1-score" },
        { label: "可视化分析", detail: "ROC曲线、校准曲线、决策曲线(DCA)" },
        { label: "模型解释", detail: "SHAP值分析，识别关键特征" },
        { label: "临床转化", detail: "列线图/风险评分表构建" }
      ]
    },
    {
      title: "模型验证阶段",
      icon: Eye,
      color: "from-pink-500 to-pink-600",
      steps: [
        { label: "稳健性分析", detail: "学习曲线分析过拟合/欠拟合" },
        { label: "敏感性分析", detail: "多次重复验证确保结论稳健" },
        { label: "最终模型选择", detail: "综合性能最优的预测模型" }
      ]
    }
  ];

  const Arrow = () => (
    <div className="flex justify-center my-6">
      <ArrowDown className="w-8 h-8 text-gray-400 animate-bounce" />
    </div>
  );

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50 p-8">
      <div className="max-w-5xl mx-auto">
        {/* Header */}
        <div className="text-center mb-12">
          <div className="inline-block mb-4 px-6 py-2 bg-white rounded-full shadow-md border-2 border-blue-200">
            <span className="text-sm font-semibold text-blue-600 tracking-wide">硕士学位论文研究设计</span>
          </div>
          <h1 className="text-4xl font-bold text-gray-800 mb-3 leading-tight">
            基于机器学习的糖尿病肾病预测模型
          </h1>
          <h2 className="text-2xl font-semibold text-gray-600 mb-6">
            技术路线图
          </h2>
          <div className="flex justify-center items-center gap-3 text-sm text-gray-600">
            <span className="px-3 py-1 bg-blue-100 rounded-full">研究者: 蒋灵堉</span>
            <span className="px-3 py-1 bg-purple-100 rounded-full">导师: 田肃岩</span>
            <span className="px-3 py-1 bg-emerald-100 rounded-full">数据源: NHANES 2017-2018</span>
          </div>
        </div>

        {/* Flowchart */}
        <div className="space-y-0">
          {phases.map((phase, phaseIndex) => {
            const Icon = phase.icon;
            return (
              <React.Fragment key={phaseIndex}>
                <div className="relative">
                  {/* Phase Card */}
                  <div className="bg-white rounded-2xl shadow-lg hover:shadow-xl transition-all duration-300 overflow-hidden border border-gray-200">
                    {/* Phase Header */}
                    <div className={`bg-gradient-to-r ${phase.color} p-6 text-white`}>
                      <div className="flex items-center gap-4">
                        <div className="bg-white/20 backdrop-blur-sm p-3 rounded-xl">
                          <Icon className="w-7 h-7" />
                        </div>
                        <div>
                          <div className="text-sm font-medium opacity-90 mb-1">阶段 {phaseIndex + 1}</div>
                          <h3 className="text-2xl font-bold">{phase.title}</h3>
                        </div>
                      </div>
                    </div>

                    {/* Steps */}
                    <div className="p-6">
                      <div className="space-y-4">
                        {phase.steps.map((step, stepIndex) => (
                          <div 
                            key={stepIndex}
                            className={`flex items-start gap-4 p-4 rounded-xl transition-all duration-200 ${
                              step.highlight 
                                ? 'bg-gradient-to-r from-amber-50 to-orange-50 border-2 border-orange-200' 
                                : 'bg-gray-50 hover:bg-gray-100'
                            }`}
                          >
                            <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold ${
                              step.highlight 
                                ? 'bg-gradient-to-br from-orange-400 to-orange-600 text-white' 
                                : 'bg-gradient-to-br from-gray-200 to-gray-300 text-gray-700'
                            }`}>
                              {stepIndex + 1}
                            </div>
                            <div className="flex-1 min-w-0">
                              <div className={`font-semibold mb-1 ${step.highlight ? 'text-orange-900' : 'text-gray-800'}`}>
                                {step.label}
                              </div>
                              <div className={`text-sm leading-relaxed ${step.highlight ? 'text-orange-700' : 'text-gray-600'}`}>
                                {step.detail}
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>

                {/* Arrow between phases */}
                {phaseIndex < phases.length - 1 && <Arrow />}
              </React.Fragment>
            );
          })}
        </div>

        {/* Final Output */}
        <div className="mt-8 bg-gradient-to-r from-green-500 to-emerald-600 rounded-2xl shadow-xl p-8 text-white">
          <div className="flex items-center gap-4 mb-4">
            <div className="bg-white/20 backdrop-blur-sm p-3 rounded-xl">
              <CheckCircle className="w-8 h-8" />
            </div>
            <h3 className="text-2xl font-bold">研究产出</h3>
          </div>
          <div className="grid md:grid-cols-2 gap-4">
            <div className="bg-white/10 backdrop-blur-sm rounded-xl p-4">
              <div className="font-semibold mb-2">✓ 经过验证的DKD风险预测模型</div>
              <div className="text-sm text-green-100">高准确度、可解释的临床预测工具</div>
            </div>
            <div className="bg-white/10 backdrop-blur-sm rounded-xl p-4">
              <div className="font-semibold mb-2">✓ 关键风险因素识别</div>
              <div className="text-sm text-green-100">基于SHAP值的特征重要性分析</div>
            </div>
            <div className="bg-white/10 backdrop-blur-sm rounded-xl p-4">
              <div className="font-semibold mb-2">✓ 临床应用工具</div>
              <div className="text-sm text-green-100">列线图/风险评分表，便于临床推广</div>
            </div>
            <div className="bg-white/10 backdrop-blur-sm rounded-xl p-4">
              <div className="font-semibold mb-2">✓ 多维度性能评估</div>
              <div className="text-sm text-green-100">ROC、校准曲线、DCA等全面评价</div>
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="mt-8 text-center text-sm text-gray-500">
          <p>吉林大学公共卫生学院 • 流行病与卫生统计专业 • 2025-2026学年</p>
        </div>
      </div>
    </div>
  );
}
