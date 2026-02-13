# ============================================================
# 锂同位素阈值回归分析 - 完整版
# 目的: 找到Li6和Li7差异消失的浓度阈值点
# 作者: AI助手
# 日期: 2024
# ============================================================

# ============================================================
# 第一部分: 环境准备和包安装
# ============================================================

# 检查并安装必要的R包
required_packages <- c("segmented",      # 分段回归(主要方法)
                       "strucchange",    # 结构突变检测
                       "ggplot2",        # 高级绘图
                       "readxl",         # 读取Excel文件
                       "dplyr",          # 数据处理
                       "xml2")           # 读取XML文件(可选)

install_if_missing <- function(pkg) {
  if (!require(pkg, character.only = TRUE, quietly = TRUE)) {
    install.packages(pkg, dependencies = TRUE)
    library(pkg, character.only = TRUE)
  }
}

cat("正在检查并安装必要的R包...\n")
for (pkg in required_packages) {
  install_if_missing(pkg)
}
cat("包安装完成!\n\n")

# 加载所有包
library(segmented)
library(strucchange)
library(ggplot2)
library(dplyr)
library(readxl)

# ============================================================
# 第二部分: 数据读取和预处理
# ============================================================

# 方法1: 从Excel文件读取(推荐)
# 如果你的数据已经是Excel格式,使用这个方法
read_data_from_excel <- function(file_path) {
  cat("正在从Excel文件读取数据...\n")
  data <- read_excel(file_path)
  cat("数据读取成功! 共", nrow(data), "行数据\n")
  return(data)
}

# 方法2: 从CSV文件读取
read_data_from_csv <- function(file_path) {
  cat("正在从CSV文件读取数据...\n")
  data <- read.csv(file_path, stringsAsFactors = FALSE)
  cat("数据读取成功! 共", nrow(data), "行数据\n")
  return(data)
}

# 方法3: 从XML文件读取(需要根据实际XML结构调整)
read_data_from_xml <- function(file_path) {
  cat("正在尝试从XML文件读取数据...\n")
  if (require("xml2", quietly = TRUE)) {
    library(xml2)
    # 这里需要根据你的XML实际结构来调整
    # 通用方法: 在Excel中打开XML,然后另存为.xlsx格式
    cat("提示: XML文件建议在Excel中打开后另存为.xlsx格式\n")
    cat("然后使用方法1读取\n")
    return(NULL)
  }
}

# 方法4: 手动输入数据(如果数据量不大)
# 请将你的实际数据替换下面的示例数据
create_example_data <- function() {
  cat("使用示例数据...\n")
  # 示例数据 - 请替换为你的实际数据
  data <- data.frame(
    浓度 = c(0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0,
            1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0,
            2.2, 2.4, 2.6, 2.8, 3.0, 3.5, 4.0, 4.5, 5.0),
    Li6 = c(7.5, 7.8, 8.1, 8.4, 8.7, 9.0, 9.3, 9.5, 9.7, 9.9,
           10.0, 10.1, 10.2, 10.25, 10.3, 10.32, 10.33, 10.34, 10.35, 10.35,
           10.35, 10.36, 10.36, 10.36, 10.36, 10.36, 10.36, 10.36, 10.36),
    Li7 = c(92.5, 92.2, 91.9, 91.6, 91.3, 91.0, 90.7, 90.5, 90.3, 90.1,
           90.0, 89.9, 89.8, 89.75, 89.7, 89.68, 89.67, 89.66, 89.65, 89.65,
           89.65, 89.64, 89.64, 89.64, 89.64, 89.64, 89.64, 89.64, 89.64)
  )
  return(data)
}

# ============================================================
# 数据标准化函数
# ============================================================

standardize_column_names <- function(data) {
  # 自动识别并标准化列名
  colnames_lower <- tolower(colnames(data))
  
  # 查找浓度列
  conc_patterns <- c("浓度", "concentration", "conc", "con", "c")
  conc_idx <- grep(paste(conc_patterns, collapse = "|"), colnames_lower)
  if (length(conc_idx) > 0) {
    colnames(data)[conc_idx[1]] <- "浓度"
  }
  
  # 查找Li6列
  li6_patterns <- c("li6", "li-6", "锂6", "6")
  li6_idx <- grep(paste(li6_patterns, collapse = "|"), colnames_lower)
  if (length(li6_idx) > 0) {
    colnames(data)[li6_idx[1]] <- "Li6"
  }
  
  # 查找Li7列
  li7_patterns <- c("li7", "li-7", "锂7", "7")
  li7_idx <- grep(paste(li7_patterns, collapse = "|"), colnames_lower)
  if (length(li7_idx) > 0) {
    colnames(data)[li7_idx[1]] <- "Li7"
  }
  
  return(data)
}

# ============================================================
# 数据读取主函数 - 请根据你的实际情况修改
# ============================================================

# 方式A: 从Excel文件读取(推荐)
# data_raw <- read_data_from_excel("你的文件路径.xlsx")

# 方式B: 从CSV文件读取
# 如果已经运行了"读取XML数据.R"并生成了CSV文件，使用这个：
# data_raw <- read_data_from_csv("带浓度的数据.csv")
# 或者
# data_raw <- read_data_from_csv("提取的XML数据.csv")

# 方式C: 使用示例数据(请替换为你的实际数据)
# data_raw <- create_example_data()

# ============================================================
# 当前设置：使用示例数据
# 请根据你的实际情况取消注释上面的相应行
# ============================================================
data_raw <- create_example_data()

# 标准化列名
data_raw <- standardize_column_names(data_raw)

# 检查必需的列是否存在
required_cols <- c("浓度", "Li6", "Li7")
missing_cols <- setdiff(required_cols, colnames(data_raw))

if (length(missing_cols) > 0) {
  cat("错误: 缺少必需的列:", paste(missing_cols, collapse = ", "), "\n")
  cat("当前列名:", paste(colnames(data_raw), collapse = ", "), "\n")
  cat("请检查数据文件或手动指定列名\n")
  stop("数据格式不正确")
}

# 转换为数值型
data_raw$浓度 <- as.numeric(data_raw$浓度)
data_raw$Li6 <- as.numeric(data_raw$Li6)
data_raw$Li7 <- as.numeric(data_raw$Li7)

# 移除缺失值
data <- na.omit(data_raw[, required_cols])

# 按浓度排序
data <- data[order(data$浓度), ]

# 计算Li6和Li7的差异(绝对值)
data$差异 <- abs(data$Li6 - data$Li7)

# 显示数据概况
cat("\n========== 数据概况 ==========\n")
cat("数据行数:", nrow(data), "\n")
cat("浓度范围:", min(data$浓度), "-", max(data$浓度), "\n")
cat("差异范围:", min(data$差异), "-", max(data$差异), "\n")
cat("\n前6行数据:\n")
print(head(data))
cat("\n")

# ============================================================
# 第三部分: 数据可视化探索
# ============================================================

cat("========== 生成探索性图表 ==========\n")

# 图1: Li6和Li7随浓度变化的趋势
p1 <- ggplot(data, aes(x = 浓度)) +
  geom_line(aes(y = Li6, color = "Li6"), linewidth = 1.2) +
  geom_line(aes(y = Li7, color = "Li7"), linewidth = 1.2) +
  geom_point(aes(y = Li6, color = "Li6"), size = 2.5) +
  geom_point(aes(y = Li7, color = "Li7"), size = 2.5) +
  scale_color_manual(values = c("Li6" = "#2E86AB", "Li7" = "#A23B72"),
                     name = "同位素") +
  labs(title = "Li6和Li7随浓度的变化趋势",
       x = "浓度", y = "同位素比例",
       subtitle = "观察同位素数值随浓度的变化模式") +
  theme_minimal(base_size = 12) +
  theme(plot.title = element_text(hjust = 0.5, size = 16, face = "bold"),
        plot.subtitle = element_text(hjust = 0.5, size = 11),
        legend.position = "right")

print(p1)
ggsave("图1_Li6_Li7趋势图.png", p1, width = 10, height = 6, dpi = 300)

# 图2: 差异随浓度变化的趋势
p2 <- ggplot(data, aes(x = 浓度, y = 差异)) +
  geom_line(color = "#D62828", linewidth = 1.2) +
  geom_point(color = "#D62828", size = 3, alpha = 0.7) +
  labs(title = "Li6-Li7差异随浓度的变化",
       x = "浓度", y = "差异绝对值",
       subtitle = "差异越小,表示两个同位素越接近") +
  theme_minimal(base_size = 12) +
  theme(plot.title = element_text(hjust = 0.5, size = 16, face = "bold"),
        plot.subtitle = element_text(hjust = 0.5, size = 11))

print(p2)
ggsave("图2_差异趋势图.png", p2, width = 10, height = 6, dpi = 300)

# ============================================================
# 第四部分: 阈值回归分析 - 方法一: Segmented分段回归
# ============================================================

cat("\n========== 方法一: Segmented分段回归 ==========\n")
cat("这是最推荐的方法,统计学上最严谨\n\n")

# 步骤1: 拟合初始线性模型
cat("步骤1: 拟合初始线性模型...\n")
lm_model <- lm(差异 ~ 浓度, data = data)
cat("初始模型R² =", round(summary(lm_model)$r.squared, 4), "\n")

# 步骤2: 分段回归
cat("步骤2: 进行分段回归分析...\n")

# 设置初始断点猜测值(使用中位数)
initial_breakpoint <- median(data$浓度)
cat("初始断点猜测值:", initial_breakpoint, "\n")

# 尝试分段回归
seg_model <- NULL
try_count <- 0
psi_candidates <- c(
  quantile(data$浓度, 0.3),
  quantile(data$浓度, 0.4),
  quantile(data$浓度, 0.5),
  quantile(data$浓度, 0.6),
  quantile(data$浓度, 0.7)
)

for (psi_val in psi_candidates) {
  try_count <- try_count + 1
  cat("尝试初始值", try_count, ":", psi_val, "...")
  
  seg_model <- tryCatch({
    segmented(lm_model, 
              seg.Z = ~浓度, 
              psi = psi_val,
              control = seg.control(display = FALSE, 
                                    n.boot = 50,
                                    it.max = 100))
  }, error = function(e) {
    return(NULL)
  })
  
  if (!is.null(seg_model)) {
    cat(" 成功!\n")
    break
  } else {
    cat(" 失败\n")
  }
}

if (!is.null(seg_model)) {
  # 提取断点(阈值)
  breakpoint <- seg_model$psi[, "Est."]
  breakpoint_se <- seg_model$psi[, "St.Err"]
  breakpoint_ci_lower <- breakpoint - 1.96 * breakpoint_se
  breakpoint_ci_upper <- breakpoint + 1.96 * breakpoint_se
  
  cat("\n========== 分段回归结果 ==========\n")
  cat(sprintf("检测到的阈值浓度: %.4f\n", breakpoint))
  cat(sprintf("标准误: %.4f\n", breakpoint_se))
  cat(sprintf("95%%置信区间: [%.4f, %.4f]\n", 
              breakpoint_ci_lower, breakpoint_ci_upper))
  
  # 查看详细统计结果
  cat("\n详细统计结果:\n")
  print(summary(seg_model))
  
  # 提取分段斜率
  slopes <- slope(seg_model)
  cat("\n分段斜率:\n")
  print(slopes)
  
  # 计算拟合值
  data$fitted_seg <- fitted(seg_model)
  
  # 绘制分段回归结果图
  p3 <- ggplot(data, aes(x = 浓度, y = 差异)) +
    geom_point(size = 3, color = "#2E86AB", alpha = 0.7) +
    geom_line(aes(y = fitted_seg), color = "#D62828", linewidth = 1.5) +
    geom_vline(xintercept = breakpoint, 
               linetype = "dashed", 
               color = "#06A77D", 
               linewidth = 1.2) +
    geom_rect(aes(xmin = breakpoint_ci_lower, 
                  xmax = breakpoint_ci_upper,
                  ymin = -Inf, ymax = Inf),
              fill = "#06A77D", alpha = 0.1, inherit.aes = FALSE) +
    annotate("text", 
             x = breakpoint, 
             y = max(data$差异) * 0.95,
             label = sprintf("阈值 = %.3f\n(95%% CI: %.3f - %.3f)", 
                            breakpoint, 
                            breakpoint_ci_lower,
                            breakpoint_ci_upper),
             color = "#06A77D", 
             size = 4.5, 
             hjust = -0.05,
             fontface = "bold") +
    labs(title = "分段回归检测阈值点",
         x = "浓度", 
         y = "Li6-Li7差异",
         subtitle = "红色曲线为分段回归拟合,绿色虚线标示阈值点及置信区间") +
    theme_minimal(base_size = 12) +
    theme(plot.title = element_text(hjust = 0.5, size = 16, face = "bold"),
          plot.subtitle = element_text(hjust = 0.5, size = 11))
  
  print(p3)
  ggsave("图3_分段回归结果.png", p3, width = 11, height = 7, dpi = 300)
  
  # 保存阈值结果
  threshold_segmented <- breakpoint
  
} else {
  cat("\n警告: 分段回归未能检测到明显的断点\n")
  cat("可能原因:\n")
  cat("1. 数据点太少\n")
  cat("2. 数据中没有明显的结构变化\n")
  cat("3. 需要调整初始值\n")
  threshold_segmented <- NA
}

# ============================================================
# 第五部分: 阈值回归分析 - 方法二: 结构突变检测
# ============================================================

cat("\n========== 方法二: 结构突变检测 ==========\n")
cat("使用strucchange包检测结构突变点\n\n")

# 检测断点
bp_test <- breakpoints(差异 ~ 浓度, data = data, h = 0.15)

cat("BIC信息准则分析:\n")
print(summary(bp_test))

# 提取最优断点
if (length(bp_test$breakpoints) > 0 && !is.na(bp_test$breakpoints[1])) {
  optimal_bp_index <- bp_test$breakpoints[1]
  optimal_concentration <- data$浓度[optimal_bp_index]
  
  cat("\n检测到的结构突变点:\n")
  cat(sprintf("浓度阈值: %.4f\n", optimal_concentration))
  
  # 计算置信区间
  ci_bp <- confint(bp_test, level = 0.95)
  cat("\n断点置信区间:\n")
  print(ci_bp)
  
  threshold_breakpoints <- optimal_concentration
  
} else {
  cat("\n未检测到显著的结构突变点\n")
  threshold_breakpoints <- NA
}

# ============================================================
# 第六部分: 阈值回归分析 - 方法三: 移动窗口稳定性分析
# ============================================================

cat("\n========== 方法三: 移动窗口差异稳定性分析 ==========\n")
cat("通过计算移动标准差找到差异最稳定的点\n\n")

# 设置窗口大小(可根据数据量调整)
window_size <- min(5, floor(nrow(data) / 3))
cat("窗口大小:", window_size, "\n")

# 计算移动标准差
data$rolling_sd <- NA
data$rolling_mean <- NA

for (i in window_size:nrow(data)) {
  window_data <- data$差异[(i-window_size+1):i]
  data$rolling_sd[i] <- sd(window_data)
  data$rolling_mean[i] <- mean(window_data)
}

# 找到标准差最小的点(差异最稳定)
valid_sd <- data$rolling_sd[!is.na(data$rolling_sd)]
if (length(valid_sd) > 0) {
  stable_point_idx <- which.min(data$rolling_sd) + window_size - 1
  stable_point_idx <- min(stable_point_idx, nrow(data))
  stable_concentration <- data$浓度[stable_point_idx]
  
  cat(sprintf("差异稳定点: 浓度 = %.4f\n", stable_concentration))
  cat(sprintf("该点的移动标准差 = %.6f\n", data$rolling_sd[stable_point_idx]))
  cat(sprintf("该点的平均差异 = %.4f\n", data$rolling_mean[stable_point_idx]))
  
  threshold_rolling <- stable_concentration
  
  # 绘制移动标准差图
  p4 <- ggplot(data, aes(x = 浓度, y = rolling_sd)) +
    geom_line(color = "#7209B7", linewidth = 1.2) +
    geom_point(color = "#7209B7", size = 2.5, alpha = 0.7) +
    geom_vline(xintercept = stable_concentration, 
               linetype = "dashed", 
               color = "#06A77D", 
               linewidth = 1.2) +
    annotate("text", 
             x = stable_concentration, 
             y = max(data$rolling_sd, na.rm = TRUE) * 0.9,
             label = sprintf("稳定点 = %.3f", stable_concentration),
             color = "#06A77D", 
             size = 4.5, 
             hjust = -0.1,
             fontface = "bold") +
    labs(title = "移动窗口标准差分析",
         x = "浓度", 
         y = sprintf("移动标准差(窗口=%d)", window_size),
         subtitle = "标准差最小点表示差异最稳定") +
    theme_minimal(base_size = 12) +
    theme(plot.title = element_text(hjust = 0.5, size = 16, face = "bold"),
          plot.subtitle = element_text(hjust = 0.5, size = 11))
  
  print(p4)
  ggsave("图4_移动标准差分析.png", p4, width = 10, height = 6, dpi = 300)
  
} else {
  cat("无法计算移动标准差(数据点太少)\n")
  threshold_rolling <- NA
}

# ============================================================
# 第七部分: 阈值回归分析 - 方法四: 梯度变化检测
# ============================================================

cat("\n========== 方法四: 梯度变化分析 ==========\n")
cat("通过计算差异的变化率(梯度)找到稳定点\n\n")

# 计算差异的一阶导数(梯度)
data$gradient <- c(NA, diff(data$差异) / diff(data$浓度))

# 设置梯度阈值(可调整)
threshold_gradient <- 0.01
cat("梯度阈值:", threshold_gradient, "\n")

# 找到梯度接近0的点(变化最小)
stable_gradient_idx <- which(abs(data$gradient) < threshold_gradient & 
                              !is.na(data$gradient))

if (length(stable_gradient_idx) > 0) {
  gradient_stable_conc <- data$浓度[min(stable_gradient_idx)]
  cat(sprintf("梯度稳定点: 浓度 = %.4f\n", gradient_stable_conc))
  cat(sprintf("该点的梯度值 = %.6f\n", 
              data$gradient[min(stable_gradient_idx)]))
  
  threshold_gradient_method <- gradient_stable_conc
  
  # 绘制梯度图
  p5 <- ggplot(data, aes(x = 浓度, y = gradient)) +
    geom_line(color = "#F77F00", linewidth = 1.2) +
    geom_point(color = "#F77F00", size = 2.5, alpha = 0.7) +
    geom_hline(yintercept = 0, linetype = "dashed", color = "gray50", linewidth = 0.8) +
    geom_hline(yintercept = c(-threshold_gradient, threshold_gradient), 
               linetype = "dotted", color = "#D62828", linewidth = 0.8) +
    geom_vline(xintercept = gradient_stable_conc, 
               linetype = "dashed", 
               color = "#06A77D", 
               linewidth = 1.2) +
    annotate("text", 
             x = gradient_stable_conc, 
             y = max(abs(data$gradient), na.rm = TRUE) * 0.8,
             label = sprintf("稳定点 = %.3f", gradient_stable_conc),
             color = "#06A77D", 
             size = 4.5, 
             hjust = -0.1,
             fontface = "bold") +
    labs(title = "差异梯度分析",
         x = "浓度", 
         y = "差异变化率(梯度)",
         subtitle = "梯度接近0表示差异趋于稳定") +
    theme_minimal(base_size = 12) +
    theme(plot.title = element_text(hjust = 0.5, size = 16, face = "bold"),
        plot.subtitle = element_text(hjust = 0.5, size = 11))
  
  print(p5)
  ggsave("图5_梯度分析.png", p5, width = 10, height = 6, dpi = 300)
  
} else {
  cat("未找到梯度稳定点,可能需要调整阈值\n")
  threshold_gradient_method <- NA
}

# ============================================================
# 第八部分: 综合结果汇总
# ============================================================

cat("\n", paste(rep("=", 70), collapse = ""), "\n")
cat("综合分析结果汇总\n")
cat(paste(rep("=", 70), collapse = ""), "\n\n")

# 创建结果汇总表
results_summary <- data.frame(
  方法 = c("分段回归(Segmented)", 
          "结构突变检测(Breakpoints)", 
          "移动窗口稳定性分析",
          "梯度变化检测"),
  检测阈值 = c(
    ifelse(!is.na(threshold_segmented), 
           sprintf("%.4f", threshold_segmented), 
           "未检测到"),
    ifelse(!is.na(threshold_breakpoints), 
           sprintf("%.4f", threshold_breakpoints), 
           "未检测到"),
    ifelse(!is.na(threshold_rolling), 
           sprintf("%.4f", threshold_rolling), 
           "未检测到"),
    ifelse(!is.na(threshold_gradient_method), 
           sprintf("%.4f", threshold_gradient_method), 
           "未检测到")
  ),
  备注 = c(
    ifelse(!is.na(threshold_segmented), 
           "推荐方法,提供置信区间", 
           ""),
    ifelse(!is.na(threshold_breakpoints), 
           "可检测多个断点", 
           ""),
    ifelse(!is.na(threshold_rolling), 
           "直观易懂", 
           ""),
    ifelse(!is.na(threshold_gradient_method), 
           "检测变化速率", 
           "")
  )
)

print(results_summary)

# 计算综合阈值(如果有多个方法检测到)
detected_thresholds <- c(
  threshold_segmented,
  threshold_breakpoints,
  threshold_rolling,
  threshold_gradient_method
)
detected_thresholds <- detected_thresholds[!is.na(detected_thresholds)]

if (length(detected_thresholds) > 0) {
  cat("\n所有方法检测到的阈值:\n")
  for (i in 1:length(detected_thresholds)) {
    cat(sprintf("  方法%d: %.4f\n", i, detected_thresholds[i]))
  }
  
  # 计算平均值作为综合阈值
  final_threshold <- mean(detected_thresholds)
  cat(sprintf("\n综合阈值(平均值): %.4f\n", final_threshold))
  cat(sprintf("阈值范围: [%.4f, %.4f]\n", 
              min(detected_thresholds), 
              max(detected_thresholds)))
}

# 保存结果
write.csv(results_summary, "阈值分析结果汇总.csv", row.names = FALSE, fileEncoding = "UTF-8")
write.csv(data, "处理后的完整数据.csv", row.names = FALSE, fileEncoding = "UTF-8")

cat("\n结果已保存到:\n")
cat("  - 阈值分析结果汇总.csv\n")
cat("  - 处理后的完整数据.csv\n")

# ============================================================
# 第九部分: 生成综合可视化图表
# ============================================================

cat("\n========== 生成综合可视化图表 ==========\n")

# 创建综合对比图
if (!is.na(threshold_segmented)) {
  p_comprehensive <- ggplot(data, aes(x = 浓度, y = 差异)) +
    geom_point(size = 3, color = "#2E86AB", alpha = 0.7) +
    geom_line(aes(y = fitted_seg), color = "#D62828", linewidth = 1.5) +
    geom_vline(xintercept = threshold_segmented, 
               linetype = "dashed", 
               color = "#06A77D", 
               linewidth = 1.2,
               alpha = 0.8) +
    annotate("text", 
             x = threshold_segmented, 
             y = max(data$差异) * 0.95,
             label = sprintf("阈值 = %.3f", threshold_segmented),
             color = "#06A77D", 
             size = 5, 
             hjust = -0.05,
             fontface = "bold") +
    labs(title = "锂同位素阈值回归分析 - 综合结果",
         x = "浓度", 
         y = "Li6-Li7差异",
         subtitle = "红色曲线为分段回归拟合,绿色虚线标示检测到的阈值点") +
    theme_minimal(base_size = 13) +
    theme(plot.title = element_text(hjust = 0.5, size = 18, face = "bold"),
          plot.subtitle = element_text(hjust = 0.5, size = 12))
  
  print(p_comprehensive)
  ggsave("图6_综合结果图.png", p_comprehensive, width = 12, height = 7, dpi = 300)
}

# ============================================================
# 第十部分: 使用说明和建议
# ============================================================

cat("\n", paste(rep("=", 70), collapse = ""), "\n")
cat("使用说明和建议\n")
cat(paste(rep("=", 70), collapse = ""), "\n")
cat("1. 数据准备:\n")
cat("   - 确保数据包含三列: 浓度, Li6, Li7\n")
cat("   - 如果数据是Excel格式,使用read_data_from_excel()函数\n")
cat("   - 如果数据是CSV格式,使用read_data_from_csv()函数\n")
cat("   - 如果数据量不大,可以直接在脚本中修改create_example_data()函数\n\n")

cat("2. 方法选择:\n")
cat("   - 方法一(分段回归)是最推荐的方法,统计学上最严谨\n")
cat("   - 建议综合多个方法的结果来确定最终阈值\n")
cat("   - 如果某个方法失败,可以尝试其他方法\n\n")

cat("3. 结果解读:\n")
cat("   - 阈值点表示Li6和Li7差异开始稳定的浓度\n")
cat("   - 置信区间越窄,阈值估计越精确\n")
cat("   - 建议结合生物学意义来解释结果\n\n")

cat("4. 参数调整:\n")
cat("   - 如果分段回归失败,可以尝试不同的初始值(psi参数)\n")
cat("   - 移动窗口大小可以根据数据量调整(window_size)\n")
cat("   - 梯度阈值可以根据数据特点调整(threshold_gradient)\n\n")

cat("5. 生成的文件:\n")
cat("   - 图1_Li6_Li7趋势图.png: 同位素趋势图\n")
cat("   - 图2_差异趋势图.png: 差异变化图\n")
cat("   - 图3_分段回归结果.png: 分段回归结果(最重要)\n")
cat("   - 图4_移动标准差分析.png: 移动标准差分析\n")
cat("   - 图5_梯度分析.png: 梯度分析\n")
cat("   - 图6_综合结果图.png: 综合结果图\n")
cat("   - 阈值分析结果汇总.csv: 结果汇总表\n")
cat("   - 处理后的完整数据.csv: 处理后的数据\n\n")

cat("分析完成! 请查看生成的图表和CSV文件。\n")
cat(paste(rep("=", 70), collapse = ""), "\n")
