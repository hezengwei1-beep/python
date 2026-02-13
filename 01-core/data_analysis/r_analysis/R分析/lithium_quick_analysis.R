# ============================================================
# 锂同位素阈值分析 - 简化快速版本
# ============================================================

# 1. 安装必要的包(首次使用时运行)
install.packages(c("segmented", "ggplot2", "readxl"))

# 2. 加载包
library(segmented)
library(ggplot2)
library(readxl)

# 3. 读取数据
# 方式A: 如果是Excel文件
# data <- read_excel("你的文件路径.xlsx")

# 方式B: 如果是CSV文件
# data <- read.csv("你的文件路径.csv")

# 方式C: 直接输入数据(示例)
data <- data.frame(
  浓度 = c(0.1, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0),
  Li6 = c(7.5, 8.7, 9.9, 10.3, 10.35, 10.36, 10.36, 10.36, 10.36, 10.36),
  Li7 = c(92.5, 91.3, 90.1, 89.7, 89.65, 89.64, 89.64, 89.64, 89.64, 89.64)
)

# 4. 计算差异
data$差异 <- abs(data$Li6 - data$Li7)

# 5. 拟合线性模型
model <- lm(差异 ~ 浓度, data = data)

# 6. 分段回归找阈值
seg_model <- segmented(model, seg.Z = ~浓度, psi = median(data$浓度))

# 7. 提取阈值点
threshold <- seg_model$psi[, "Est."]
cat("检测到的阈值浓度:", threshold, "\n")

# 8. 可视化
plot(data$浓度, data$差异, pch = 19, cex = 1.5,
     xlab = "浓度", ylab = "Li6-Li7差异",
     main = "锂同位素阈值分析")
lines(seg_model, col = "red", lwd = 2)
abline(v = threshold, col = "blue", lty = 2, lwd = 2)
legend("topright", legend = c("数据点", "拟合曲线", "阈值点"),
       col = c("black", "red", "blue"), 
       pch = c(19, NA, NA), lty = c(NA, 1, 2), lwd = 2)

# 9. 输出详细结果
summary(seg_model)
