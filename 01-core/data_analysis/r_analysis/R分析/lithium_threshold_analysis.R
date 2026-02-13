# ============================================================
# 锂同位素阈值回归分析脚本
# 目的: 找到Li6和Li7差异消失的浓度阈值点
# ============================================================

# 安装并加载必要的包
if (!require("readxl")) install.packages("readxl")
if (!require("segmented")) install.packages("segmented")
if (!require("strucchange")) install.packages("strucchange")
if (!require("ggplot2")) install.packages("ggplot2")
if (!require("dplyr")) install.packages("dplyr")

library(readxl)
library(segmented)
library(strucchange)
library(ggplot2)
library(dplyr)

# ============================================================
# 1. 数据读取和准备
# ============================================================

# 读取Excel数据 (请根据实际文件路径修改)
# data <- read_excel("尿血LI.xml")  # 如果是Excel文件,改为 .xlsx

# 示例:假设数据结构如下
# 列名: 浓度(Concentration), Li6, Li7

# 由于XML格式,需要先转换。这里提供两种方法:

# 方法1: 如果你有Excel版本,直接读取
# data <- read_excel("你的文件路径.xlsx")

# 方法2: 手动输入数据示例(请替换为你的实际数据)
data <- data.frame(
  Concentration = c(0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0,
                    1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0,
                    2.2, 2.4, 2.6, 2.8, 3.0, 3.5, 4.0, 4.5, 5.0),
  Li6 = c(7.5, 7.8, 8.1, 8.4, 8.7, 9.0, 9.3, 9.5, 9.7, 9.9,
          10.0, 10.1, 10.2, 10.25, 10.3, 10.32, 10.33, 10.34, 10.35, 10.35,
          10.35, 10.36, 10.36, 10.36, 10.36, 10.36, 10.36, 10.36, 10.36),
  Li7 = c(92.5, 92.2, 91.9, 91.6, 91.3, 91.0, 90.7, 90.5, 90.3, 90.1,
          90.0, 89.9, 89.8, 89.75, 89.7, 89.68, 89.67, 89.66, 89.65, 89.65,
          89.65, 89.64, 89.64, 89.64, 89.64, 89.64, 89.64, 89.64, 89.64)
)

# 计算Li6和Li7的差异(绝对值)
data$Difference <- abs(data$Li6 - data$Li7)

# 查看数据概况
print("数据概况:")
print(head(data))
print(summary(data))

# ============================================================
# 2. 可视化初步探索
# ============================================================

# 绘制Li6、Li7随浓度变化的趋势图
p1 <- ggplot(data, aes(x = Concentration)) +
  geom_line(aes(y = Li6, color = "Li6"), linewidth = 1) +
  geom_line(aes(y = Li7, color = "Li7"), linewidth = 1) +
  geom_point(aes(y = Li6, color = "Li6"), size = 2) +
  geom_point(aes(y = Li7, color = "Li7"), size = 2) +
  labs(title = "Li6和Li7随浓度的变化趋势",
       x = "浓度", y = "同位素比例",
       color = "同位素") +
  theme_minimal() +
  theme(plot.title = element_text(hjust = 0.5, size = 14, face = "bold"))

print(p1)
ggsave("Li_isotopes_trend.png", p1, width = 10, height = 6)

# 绘制差异随浓度变化的趋势图
p2 <- ggplot(data, aes(x = Concentration, y = Difference)) +
  geom_line(color = "darkred", linewidth = 1) +
  geom_point(color = "darkred", size = 3) +
  labs(title = "Li6-Li7差异随浓度的变化",
       x = "浓度", y = "差异绝对值") +
  theme_minimal() +
  theme(plot.title = element_text(hjust = 0.5, size = 14, face = "bold"))

print(p2)
ggsave("Li_difference_trend.png", p2, width = 10, height = 6)

# ============================================================
# 3. 方法一: 使用segmented包进行分段回归
# ============================================================

cat("\n========== 方法一: Segmented 分段回归 ==========\n")

# 首先拟合线性模型
lm_model <- lm(Difference ~ Concentration, data = data)

# 使用segmented进行分段回归,自动检测断点
# psi参数是断点的初始猜测值(可以设置为数据范围的中间值)
initial_breakpoint <- median(data$Concentration)

seg_model <- tryCatch({
  segmented(lm_model, seg.Z = ~Concentration, 
            psi = initial_breakpoint,
            control = seg.control(display = FALSE))
}, error = function(e) {
  cat("自动检测失败,尝试多个初始值...\n")
  NULL
})

# 如果自动检测失败,尝试多个初始值
if (is.null(seg_model)) {
  breakpoint_candidates <- quantile(data$Concentration, probs = c(0.3, 0.5, 0.7))
  
  for (bp in breakpoint_candidates) {
    seg_model <- tryCatch({
      segmented(lm_model, seg.Z = ~Concentration, 
                psi = bp,
                control = seg.control(display = FALSE))
    }, error = function(e) NULL)
    
    if (!is.null(seg_model)) break
  }
}

if (!is.null(seg_model)) {
  # 提取断点(阈值)
  breakpoint <- seg_model$psi[, "Est."]
  breakpoint_se <- seg_model$psi[, "St.Err"]
  
  cat("\n检测到的阈值点:\n")
  cat(sprintf("浓度阈值 = %.4f ± %.4f\n", breakpoint, breakpoint_se))
  cat(sprintf("95%%置信区间: [%.4f, %.4f]\n", 
              breakpoint - 1.96*breakpoint_se, 
              breakpoint + 1.96*breakpoint_se))
  
  # 绘制分段回归结果
  data$fitted_seg <- fitted(seg_model)
  
  p3 <- ggplot(data, aes(x = Concentration, y = Difference)) +
    geom_point(size = 3, color = "darkblue") +
    geom_line(aes(y = fitted_seg), color = "red", linewidth = 1.2) +
    geom_vline(xintercept = breakpoint, linetype = "dashed", 
               color = "darkgreen", linewidth = 1) +
    annotate("text", x = breakpoint, y = max(data$Difference) * 0.9,
             label = sprintf("阈值 = %.3f", breakpoint),
             color = "darkgreen", size = 5, hjust = -0.1) +
    labs(title = "分段回归检测阈值点",
         x = "浓度", y = "Li6-Li7差异",
         subtitle = sprintf("阈值点: %.4f", breakpoint)) +
    theme_minimal() +
    theme(plot.title = element_text(hjust = 0.5, size = 14, face = "bold"))
  
  print(p3)
  ggsave("segmented_regression.png", p3, width = 10, height = 6)
  
} else {
  cat("警告: 分段回归未能检测到明显的断点\n")
}

# ============================================================
# 4. 方法二: 使用strucchange包进行结构突变检测
# ============================================================

cat("\n========== 方法二: 结构突变检测 ==========\n")

# Chow检验检测结构突变
bp_test <- breakpoints(Difference ~ Concentration, data = data)

cat("\nBIC最优断点数:\n")
print(summary(bp_test))

# 提取最优断点
if (length(bp_test$breakpoints) > 0) {
  optimal_bp_index <- bp_test$breakpoints[1]
  optimal_concentration <- data$Concentration[optimal_bp_index]
  
  cat(sprintf("\n结构突变点: 浓度 = %.4f\n", optimal_concentration))
  
  # 置信区间
  ci_bp <- confint(bp_test)
  cat("\n断点置信区间:\n")
  print(ci_bp)
  
} else {
  cat("未检测到显著的结构突变点\n")
}

# ============================================================
# 5. 方法三: 移动窗口方法检测差异稳定点
# ============================================================

cat("\n========== 方法三: 移动窗口差异稳定性分析 ==========\n")

# 计算移动标准差
window_size <- 5  # 窗口大小
data$rolling_sd <- NA

for (i in window_size:nrow(data)) {
  data$rolling_sd[i] <- sd(data$Difference[(i-window_size+1):i])
}

# 找到标准差最小的点(差异最稳定)
stable_point_idx <- which.min(data$rolling_sd[window_size:nrow(data)]) + window_size - 1
stable_concentration <- data$Concentration[stable_point_idx]

cat(sprintf("\n差异稳定点: 浓度 = %.4f\n", stable_concentration))
cat(sprintf("该点的移动标准差 = %.6f\n", data$rolling_sd[stable_point_idx]))

# 绘制移动标准差图
p4 <- ggplot(data, aes(x = Concentration, y = rolling_sd)) +
  geom_line(color = "purple", linewidth = 1) +
  geom_point(color = "purple", size = 2) +
  geom_vline(xintercept = stable_concentration, 
             linetype = "dashed", color = "darkgreen", linewidth = 1) +
  annotate("text", x = stable_concentration, 
           y = max(data$rolling_sd, na.rm = TRUE) * 0.9,
           label = sprintf("稳定点 = %.3f", stable_concentration),
           color = "darkgreen", size = 5, hjust = -0.1) +
  labs(title = "移动窗口标准差分析",
       x = "浓度", y = "移动标准差(窗口=5)",
       subtitle = "标准差最小点表示差异最稳定") +
  theme_minimal() +
  theme(plot.title = element_text(hjust = 0.5, size = 14, face = "bold"))

print(p4)
ggsave("rolling_sd_analysis.png", p4, width = 10, height = 6)

# ============================================================
# 6. 方法四: 梯度变化检测
# ============================================================

cat("\n========== 方法四: 梯度变化分析 ==========\n")

# 计算差异的一阶导数(梯度)
data$gradient <- c(NA, diff(data$Difference) / diff(data$Concentration))

# 找到梯度接近0的点(变化最小)
threshold_gradient <- 0.01  # 可调整
stable_gradient_idx <- which(abs(data$gradient) < threshold_gradient & 
                                !is.na(data$gradient))

if (length(stable_gradient_idx) > 0) {
  gradient_stable_conc <- data$Concentration[min(stable_gradient_idx)]
  cat(sprintf("\n梯度稳定点: 浓度 = %.4f\n", gradient_stable_conc))
} else {
  cat("\n未找到梯度稳定点,可能需要调整阈值\n")
}

# 绘制梯度图
p5 <- ggplot(data, aes(x = Concentration, y = gradient)) +
  geom_line(color = "orange", linewidth = 1) +
  geom_point(color = "orange", size = 2) +
  geom_hline(yintercept = 0, linetype = "dashed", color = "gray50") +
  geom_hline(yintercept = c(-threshold_gradient, threshold_gradient), 
             linetype = "dotted", color = "red") +
  labs(title = "差异梯度分析",
       x = "浓度", y = "差异变化率(梯度)",
       subtitle = "梯度接近0表示差异趋于稳定") +
  theme_minimal() +
  theme(plot.title = element_text(hjust = 0.5, size = 14, face = "bold"))

print(p5)
ggsave("gradient_analysis.png", p5, width = 10, height = 6)

# ============================================================
# 7. 综合结果报告
# ============================================================

cat("\n" , paste(rep("=", 60), collapse = ""), "\n")
cat("综合分析结果汇总\n")
cat(paste(rep("=", 60), collapse = ""), "\n\n")

results <- data.frame(
  方法 = c("分段回归(Segmented)", 
          "结构突变检测(Breakpoints)", 
          "移动窗口稳定性",
          "梯度变化检测"),
  检测阈值 = c(
    ifelse(!is.null(seg_model), sprintf("%.4f", breakpoint), "未检测到"),
    ifelse(exists("optimal_concentration"), sprintf("%.4f", optimal_concentration), "未检测到"),
    sprintf("%.4f", stable_concentration),
    ifelse(exists("gradient_stable_conc"), sprintf("%.4f", gradient_stable_conc), "未检测到")
  )
)

print(results)

# 保存结果
write.csv(results, "threshold_analysis_results.csv", row.names = FALSE)
write.csv(data, "processed_data_with_metrics.csv", row.names = FALSE)

cat("\n分析完成!\n")
cat("生成的文件:\n")
cat("  - Li_isotopes_trend.png (同位素趋势图)\n")
cat("  - Li_difference_trend.png (差异趋势图)\n")
cat("  - segmented_regression.png (分段回归图)\n")
cat("  - rolling_sd_analysis.png (移动标准差图)\n")
cat("  - gradient_analysis.png (梯度分析图)\n")
cat("  - threshold_analysis_results.csv (结果汇总)\n")
cat("  - processed_data_with_metrics.csv (处理后的数据)\n")

# ============================================================
# 使用建议
# ============================================================
cat("\n", paste(rep("=", 60), collapse = ""), "\n")
cat("使用建议:\n")
cat(paste(rep("=", 60), collapse = ""), "\n")
cat("1. 请将你的实际数据替换到data变量中\n")
cat("2. 如果是Excel文件,使用read_excel()函数读取\n")
cat("3. 确保数据列名为: Concentration, Li6, Li7\n")
cat("4. 运行整个脚本查看多种方法的结果\n")
cat("5. 建议综合多个方法的结果确定最终阈值\n")
cat("6. 可根据实际情况调整窗口大小和梯度阈值参数\n")
