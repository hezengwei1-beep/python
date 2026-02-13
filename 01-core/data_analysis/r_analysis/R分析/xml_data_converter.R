# ============================================================
# XML数据转换为R可用格式
# ============================================================

# 安装和加载必要的包
if (!require("xml2")) install.packages("xml2")
if (!require("readxl")) install.packages("readxl")
if (!require("writexl")) install.packages("writexl")

library(xml2)
library(readxl)
library(writexl)

# ============================================================
# 方法1: 从XML提取数据(如果XML结构简单)
# ============================================================

xml_to_dataframe <- function(xml_file) {
  # 读取XML
  xml_data <- read_xml(xml_file)
  
  # 提取所有数据节点(需要根据实际XML结构调整)
  # 这是一个通用模板,可能需要修改
  
  # 示例1: 如果XML结构是表格形式
  rows <- xml_find_all(xml_data, ".//Row")
  
  # 提取数据
  data_list <- lapply(rows, function(row) {
    cells <- xml_find_all(row, ".//Cell/Data")
    values <- xml_text(cells)
    return(values)
  })
  
  # 转换为数据框
  df <- as.data.frame(do.call(rbind, data_list))
  
  # 如果第一行是列名
  if (nrow(df) > 0) {
    colnames(df) <- as.character(df[1, ])
    df <- df[-1, ]
  }
  
  # 转换数值列
  numeric_cols <- c("浓度", "Li6", "Li7")  # 根据实际调整
  for (col in numeric_cols) {
    if (col %in% colnames(df)) {
      df[[col]] <- as.numeric(df[[col]])
    }
  }
  
  return(df)
}

# ============================================================
# 方法2: 手动在Excel中打开XML后读取
# ============================================================

read_xml_via_excel <- function(xml_file) {
  # 步骤说明:
  cat("请按以下步骤操作:\n")
  cat("1. 在Excel中打开文件:", xml_file, "\n")
  cat("2. 另存为 .xlsx 格式,例如: 'data.xlsx'\n")
  cat("3. 运行: data <- read_excel('data.xlsx')\n")
  cat("\n然后继续使用阈值分析脚本\n")
}

# ============================================================
# 方法3: 直接手动输入数据模板
# ============================================================

create_data_template <- function() {
  cat("如果数据不多,可以直接在R中输入:\n\n")
  cat("data <- data.frame(\n")
  cat("  浓度 = c(0.1, 0.2, 0.3, ...),\n")
  cat("  Li6  = c(7.5, 7.8, 8.1, ...),\n")
  cat("  Li7  = c(92.5, 92.2, 91.9, ...)\n")
  cat(")\n\n")
  
  # 创建示例数据
  example_data <- data.frame(
    浓度 = numeric(0),
    Li6 = numeric(0),
    Li7 = numeric(0)
  )
  
  return(example_data)
}

# ============================================================
# 使用示例
# ============================================================

cat("XML数据转换工具\n")
cat("================\n\n")

# 选择方法
cat("请选择数据导入方法:\n")
cat("1. 尝试自动从XML提取\n")
cat("2. 在Excel中手动转换\n")
cat("3. 直接在R中输入数据\n\n")

# 方法1示例
cat("方法1 - 自动提取:\n")
cat("data <- xml_to_dataframe('尿血LI.xml')\n\n")

# 方法2示例
cat("方法2 - Excel转换:\n")
read_xml_via_excel("尿血LI.xml")

# 方法3示例
cat("\n方法3 - 手动输入:\n")
template <- create_data_template()
print(template)

# ============================================================
# 通用数据检查函数
# ============================================================

check_data <- function(data) {
  cat("\n数据检查结果:\n")
  cat("================\n")
  
  # 检查列名
  cat("列名:", paste(colnames(data), collapse = ", "), "\n")
  
  # 检查数据类型
  cat("\n数据类型:\n")
  print(str(data))
  
  # 检查缺失值
  cat("\n缺失值:\n")
  print(colSums(is.na(data)))
  
  # 基本统计
  cat("\n基本统计:\n")
  print(summary(data))
  
  # 数据预览
  cat("\n前6行数据:\n")
  print(head(data))
  
  return(invisible(NULL))
}

# ============================================================
# 数据标准化函数
# ============================================================

standardize_data <- function(data, conc_col = NULL, li6_col = NULL, li7_col = NULL) {
  # 如果未指定列名,尝试自动识别
  if (is.null(conc_col)) {
    conc_patterns <- c("浓度", "concentration", "conc", "Concentration")
    conc_col <- colnames(data)[grep(paste(conc_patterns, collapse = "|"), 
                                     colnames(data), ignore.case = TRUE)[1]]
  }
  
  if (is.null(li6_col)) {
    li6_patterns <- c("Li6", "li6", "Li-6", "锂6")
    li6_col <- colnames(data)[grep(paste(li6_patterns, collapse = "|"), 
                                    colnames(data), ignore.case = TRUE)[1]]
  }
  
  if (is.null(li7_col)) {
    li7_patterns <- c("Li7", "li7", "Li-7", "锂7")
    li7_col <- colnames(data)[grep(paste(li7_patterns, collapse = "|"), 
                                    colnames(data), ignore.case = TRUE)[1]]
  }
  
  # 创建标准化数据框
  standard_data <- data.frame(
    浓度 = as.numeric(data[[conc_col]]),
    Li6 = as.numeric(data[[li6_col]]),
    Li7 = as.numeric(data[[li7_col]])
  )
  
  # 移除NA
  standard_data <- na.omit(standard_data)
  
  cat("数据标准化完成!\n")
  cat("原始行数:", nrow(data), "| 标准化后:", nrow(standard_data), "\n")
  
  return(standard_data)
}

# ============================================================
# 保存为多种格式
# ============================================================

export_data <- function(data, filename_base = "lithium_data") {
  # CSV
  write.csv(data, paste0(filename_base, ".csv"), row.names = FALSE)
  cat("已保存为:", paste0(filename_base, ".csv"), "\n")
  
  # Excel
  if (require("writexl", quietly = TRUE)) {
    write_xlsx(data, paste0(filename_base, ".xlsx"))
    cat("已保存为:", paste0(filename_base, ".xlsx"), "\n")
  }
  
  # RData
  save(data, file = paste0(filename_base, ".RData"))
  cat("已保存为:", paste0(filename_base, ".RData"), "\n")
}

# ============================================================
# 完整的数据准备流程
# ============================================================

cat("\n完整数据准备示例:\n")
cat("================\n")
cat("# 1. 读取数据\n")
cat("data_raw <- xml_to_dataframe('尿血LI.xml')\n")
cat("# 或者\n")
cat("data_raw <- read_excel('数据.xlsx')\n\n")

cat("# 2. 检查数据\n")
cat("check_data(data_raw)\n\n")

cat("# 3. 标准化数据\n")
cat("data <- standardize_data(data_raw)\n\n")

cat("# 4. 导出数据\n")
cat("export_data(data, 'lithium_clean')\n\n")

cat("# 5. 继续阈值分析\n")
cat("source('lithium_threshold_analysis.R')\n")
