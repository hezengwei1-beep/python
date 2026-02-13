import os

doc_path = os.path.expanduser("~/Downloads")   # 等同于 /Users/mac/Downloads
all_items = os.listdir(doc_path)
print(doc_path)
print(all_items)
