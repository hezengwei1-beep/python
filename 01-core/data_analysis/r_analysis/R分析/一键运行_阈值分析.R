# ============================================================
# 锂同位素阈值回归分析 - 一键运行版本
# 自动读取XML数据并进行分析
# ============================================================

# 设置工作目录
setwd("/Users/mac/Documents/pyhton/R分析")

# ============================================================
# 第一步：安装和加载必要的包
# ============================================================
cat("========== 步骤1: 安装和加载R包 ==========\n")

required_packages <- c("segmented", "strucchange", "ggplot2", "readxl", "dplyr", "xml2")

install_if_missing <- function(pkg) {
  if (!require(pkg, character.only = TRUE, quietly = TRUE)) {
    install.packages(pkg, dependencies = TRUE)
    library(pkg, character.only = TRUE)
  }
}

for (pkg in required_packages) {
  install_if_missing(pkg)
}

library(segmented)
library(strucchange)
library(ggplot2)
library(dplyr)
library(xml2)

# ============================================================
# 第二步：从XML文件读取数据
# ============================================================
cat("\n========== 步骤2: 从XML文件读取数据 ==========\n")

xml_file <- "尿血LI.xml"

if (!file.exists(xml_file)) {
  stop("错误: 找不到文件 '", xml_file, "'\n请确保文件在当前目录中")
}

cat("正在读取:", xml_file, "\n")

# 读取XML
xml_data <- read_xml(xml_file)
rows <- xml_find_all(xml_data, ".//Row")

# 提取数据
data_list <- list()
row_count <- 0

for (i in seq_along(rows)) {
  cells <- xml_find_all(rows[[i]], ".//Cell/Data")
  if (length(cells) >= 3) {
    values <- xml_text(cells)
    
    # 尝试转换为数值
    li6_val <- suppressWarnings(as.numeric(values[2]))
    li7_val <- suppressWarnings(as.numeric(values[3]))
    
    # 只保留有效的数值
    if (!is.na(li6_val) && !is.na(li7_val)) {
      row_count <- row_count + 1
      data_list[[row_count]] <- list(
        样本ID = values[1],
        Li6 = li6_val,
        Li7 = li7_val,
        其他 = if(length(values) >= 4) suppressWarnings(as.numeric(values[4])) else NA
      )
    }
  }
}

# 转换为数据框
data_extracted <- do.call(rbind, lapply(data_list, function(x) {
  data.frame(
    样本ID = x$样本ID,
    Li6 = x$Li6,
    Li7 = x$Li7,
    其他 = x$其他,
    stringsAsFactors = FALSE
  )
}))

cat("成功提取", nrow(data_extracted), "行数据\n")

# ============================================================
# 第三步：确定浓度列
# ============================================================
cat("\n========== 步骤3: 确定浓度数据 ==========\n")

# 检查"其他"列是否可能是浓度
# 如果"其他"列有合理的数值范围，假设它是浓度
if (!all(is.na(data_extracted$其他))) {
  other_values <- data_extracted$其他[!is.na(data_extracted$其他)]
  other_range <- range(other_values)
  
  cat("'其他'列的数值范围:", other_range[1], "-", other_range[2], "\n")
  
  # 如果范围合理（通常是正数，且不是太大），假设它是浓度
  if (other_range[1] >= 0 && other_range[2] < 10000) {
    cat("假设'其他'列是浓度数据\n")
    data_raw <- data_extracted %>%
      filter(!is.na(其他)) %>%
      mutate(浓度 = 其他) %>%
      select(浓度, Li6, Li7) %>%
      arrange(浓度)
  } else {
    cat("警告: '其他'列的数值范围异常，可能需要手动指定浓度\n")
    cat("请检查数据，或手动创建包含浓度的数据框\n")
    
    # 如果没有明显的浓度列，使用行号作为伪浓度（仅用于测试）
    cat("使用行号作为临时浓度（仅用于测试）\n")
    data_raw <- data_extracted %>%
      mutate(浓度 = row_number()) %>%
      select(浓度, Li6, Li7)
  }
} else {
  cat("警告: 未找到浓度数据，使用行号作为临时浓度\n")
  data_raw <- data_extracted %>%
    mutate(浓度 = row_number()) %>%
    select(浓度, Li6, Li7)
}

cat("\n数据预览:\n")
print(head(data_raw, 10))

# ============================================================
# 第四步：数据预处理
# ============================================================
cat("\n========== 步骤4: 数据预处理 ==========\n")

# 确保数值型
data_raw$浓度 <- as.numeric(data_raw$浓度)
data_raw$Li6 <- as.numeric(data_raw$Li6)
data_raw$Li7 <- as.numeric(data_raw$Li7)

# 移除缺失值
data <- na.omit(data_raw)

# 按浓度排序
data <- data[order(data$浓度), ]

# 计算差异
data$差异 <- abs(data$Li6 - data$Li7)

cat("最终数据行数:", nrow(data), "\n")
cat("浓度范围:", min(data$浓度), "-", max(data$浓度), "\n")
cat("差异范围:", min(data$差异), "-", max(data$差异), "\n")

# ============================================================
# 第五步：阈值回归分析
# ============================================================
cat("\n========== 步骤5: 阈值回归分析 ==========\n")

# 拟合线性模型
lm_model <- lm(差异 ~ 浓度, data = data)

# 分段回归
cat("正在进行分段回归分析...\n")

seg_model <- NULL
psi_candidates <- quantile(data$浓度, probs = c(0.3, 0.4, 0.5, 0.6, 0.7))

for (psi_val in psi_candidates) {
  seg_model <- tryCatch({
    segmented(lm_model, 
              seg.Z = ~浓度, 
              psi = psi_val,
              control = seg.control(display = FALSE))
  }, error = function(e) NULL)
  
  if (!is.null(seg_model)) break
}

if (!is.null(seg_model)) {
  # 提取阈值
  threshold <- seg_model$psi[, "Est."]
  threshold_se <- seg_model$psi[, "St.Err"]
  threshold_ci_lower <- threshold - 1.96 * threshold_se
  threshold_ci_upper <- threshold + 1.96 * threshold_se
  
  cat("\n========== 分析结果 ==========\n")
  cat(sprintf("检测到的阈值浓度: %.4f\n", threshold))
  cat(sprintf("标准误: %.4f\n", threshold_se))
  cat(sprintf("95%%置信区间: [%.4f, %.4f]\n", 
              threshold_ci_lower, threshold_ci_upper))
  
  # 计算拟合值
  data$fitted <- fitted(seg_model)
  
  # ============================================================
  # 第六步：可视化
  # ============================================================
  cat("\n========== 步骤6: 生成图表 ==========\n")
  
  # 创建图表
  p <- ggplot(data, aes(x = 浓度, y = 差异)) +
    geom_point(size = 3, color = "steelblue", alpha = 0.7) +
    geom_line(aes(y = fitted), color = "red", linewidth = 1.5) +
    geom_vline(xintercept = threshold, 
               linetype = "dashed", 
               color = "darkgreen", 
               linewidth = 1.2) +
    annotate("text", 
             x = threshold, 
             y = max(data$差异) * 0.95,
             label = sprintf("阈值 = %.3f\n(95%% CI: %.3f - %.3f)", 
                            threshold, 
                            threshold_ci_lower,
                            threshold_ci_upper),
             color = "darkgreen", 
             size = 4.5, 
             hjust = -0.05,
             fontface = "bold") +
    labs(title = "锂同位素阈值回归分析",
         x = "浓度", 
         y = "Li6-Li7差异",
         subtitle = "红色曲线为分段回归拟合,绿色虚线标示阈值点") +
    theme_minimal(base_size = 12) +
    theme(plot.title = element_text(hjust = 0.5, size = 16, face = "bold"),
          plot.subtitle = element_text(hjust = 0.5, size = 11))
  
  print(p)
  ggsave("阈值回归分析结果.png", p, width = 10, height = 6, dpi = 300)
  
  cat("图表已保存为: 阈值回归分析结果.png\n")
  
  # 保存结果
  results <- data.frame(
    阈值浓度 = threshold,
    标准误 = threshold_se,
    置信区间下限 = threshold_ci_lower,
    置信区间上限 = threshold_ci_upper
  )
  
  write.csv(results, "阈值分析结果.csv", row.names = FALSE, fileEncoding = "UTF-8")
  write.csv(data, "分析数据.csv", row.names = FALSE, fileEncoding = "UTF-8")
  
  cat("结果已保存为: 阈值分析结果.csv\n")
  cat("数据已保存为: 分析数据.csv\n")
  
} else {
  cat("\n警告: 分段回归未能检测到明显的断点\n")
  cat("可能原因:\n")
  cat("1. 数据中没有明显的结构变化\n")
  cat("2. 数据点太少\n")
  cat("3. 浓度数据不正确\n")
  cat("\n建议:\n")
  cat("1. 检查数据是否正确\n")
  cat("2. 确认浓度列是否正确\n")
  cat("3. 查看数据可视化图表\n")
  
  # 即使没有检测到阈值，也生成基础图表
  p_basic <- ggplot(data, aes(x = 浓度, y = 差异)) +
    geom_point(size = 3, color = "steelblue", alpha = 0.7) +
    geom_smooth(method = "lm", color = "red", se = TRUE) +
    labs(title = "锂同位素差异分析",
         x = "浓度", 
         y = "Li6-Li7差异") +
    theme_minimal()
  
  print(p_basic)
  ggsave("基础分析图.png", p_basic, width = 10, height = 6, dpi = 300)
}

cat("\n========== 分析完成! ==========\n")
