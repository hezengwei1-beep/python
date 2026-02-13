# ============================================================
# XML数据读取和转换脚本
# 用于读取"尿血LI.xml"文件并转换为R可用格式
# ============================================================

# 安装必要的包
if (!require("xml2")) install.packages("xml2")
if (!require("readxl")) install.packages("readxl")
if (!require("dplyr")) install.packages("dplyr")

library(xml2)
library(dplyr)

# ============================================================
# 读取XML文件
# ============================================================
cat("正在读取XML文件...\n")
xml_file <- "尿血LI.xml"
xml_data <- read_xml(xml_file)

# 提取所有Row节点
rows <- xml_find_all(xml_data, ".//Row")

# 提取数据
extract_data <- function(rows) {
  data_list <- list()
  
  for (i in seq_along(rows)) {
    cells <- xml_find_all(rows[[i]], ".//Cell/Data")
    if (length(cells) >= 3) {
      # 提取文本内容
      values <- xml_text(cells)
      
      # 第一列通常是样本ID，第二列是Li6，第三列是Li7
      # 如果第四列存在，可能是浓度或其他指标
      if (length(values) >= 3) {
        data_list[[i]] <- list(
          样本ID = values[1],
          Li6 = as.numeric(values[2]),
          Li7 = as.numeric(values[3]),
          其他 = if(length(values) >= 4) as.numeric(values[4]) else NA
        )
      }
    }
  }
  
  # 转换为数据框
  df <- do.call(rbind, lapply(data_list, function(x) {
    data.frame(
      样本ID = x$样本ID,
      Li6 = x$Li6,
      Li7 = x$Li7,
      其他 = x$其他,
      stringsAsFactors = FALSE
    )
  }))
  
  return(df)
}

# 提取数据
data_raw <- extract_data(rows)

# 移除缺失值
data_raw <- data_raw[!is.na(data_raw$Li6) & !is.na(data_raw$Li7), ]

cat("成功读取", nrow(data_raw), "行数据\n")
cat("\n数据预览:\n")
print(head(data_raw, 20))

# ============================================================
# 检查数据结构
# ============================================================
cat("\n========== 数据统计 ==========\n")
cat("Li6范围:", min(data_raw$Li6, na.rm = TRUE), "-", max(data_raw$Li6, na.rm = TRUE), "\n")
cat("Li7范围:", min(data_raw$Li7, na.rm = TRUE), "-", max(data_raw$Li7, na.rm = TRUE), "\n")
cat("其他列范围:", min(data_raw$其他, na.rm = TRUE), "-", max(data_raw$其他, na.rm = TRUE), "\n")

# ============================================================
# 重要提示：需要确定浓度列
# ============================================================
cat("\n========== 重要提示 ==========\n")
cat("请检查数据，确定哪一列是浓度数据：\n")
cat("1. 如果'其他'列是浓度，请使用该列\n")
cat("2. 如果浓度信息在样本ID中，需要提取\n")
cat("3. 如果浓度数据在其他地方，请手动添加\n\n")

cat("当前数据列名:\n")
print(colnames(data_raw))

# ============================================================
# 保存为CSV文件供检查
# ============================================================
write.csv(data_raw, "提取的XML数据.csv", row.names = FALSE, fileEncoding = "UTF-8")
cat("\n数据已保存为: 提取的XML数据.csv\n")
cat("请检查该文件，确定浓度列，然后修改主分析脚本\n")

# ============================================================
# 如果"其他"列看起来像浓度，可以尝试使用
# ============================================================
# 检查"其他"列是否可能是浓度
if (!all(is.na(data_raw$其他))) {
  other_range <- range(data_raw$其他, na.rm = TRUE)
  cat("\n'其他'列的数值范围:", other_range[1], "-", other_range[2], "\n")
  cat("如果这个范围看起来像浓度值，可以使用该列作为浓度\n")
  
  # 创建包含浓度的数据框（假设"其他"列是浓度）
  data_with_conc <- data_raw %>%
    filter(!is.na(其他)) %>%
    mutate(浓度 = 其他) %>%
    select(浓度, Li6, Li7) %>%
    arrange(浓度)
  
  # 保存
  write.csv(data_with_conc, "带浓度的数据.csv", row.names = FALSE, fileEncoding = "UTF-8")
  cat("已创建'带浓度的数据.csv'（假设'其他'列是浓度）\n")
  cat("如果正确，可以在主分析脚本中使用该文件\n")
}
