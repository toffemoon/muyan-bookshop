# 去白底:只抠掉与画布边缘连通的近白区域(保住角色身上的白色,如围裙)
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SRC = r"C:\Users\admin\Desktop\tangmu\tangmu+_main.png"
DST = r"C:\Users\admin\Desktop\沐言书坊\web\public\tangmu.png"

im = Image.open(SRC).convert("RGB")
arr = np.asarray(im).astype(np.int16)

# 近白判定(背景是 ~250 的灰白)
near_white = (arr > 235).all(axis=2)

# 连通域标记,找出接触边框的白色区域 = 背景
labels, n = ndimage.label(near_white)
border_labels = set(labels[0, :]) | set(labels[-1, :]) | set(labels[:, 0]) | set(labels[:, -1])
border_labels.discard(0)
bg = np.isin(labels, list(border_labels))

alpha = np.where(bg, 0, 255).astype(np.uint8)

# 边缘羽化 1px,去锯齿白边
alpha_img = Image.fromarray(alpha, "L").filter(ImageFilter.GaussianBlur(1.0))
alpha = np.asarray(alpha_img)

# 把半透明边缘像素的颜色往内缩(简单 defringe:边缘像素混白的部分压暗)
rgba = np.dstack([arr.astype(np.uint8), alpha])
out = Image.fromarray(rgba, "RGBA")

# 裁掉四周全透明的空白,缩小文件
bbox = out.getbbox()
out = out.crop(bbox)
out.save(DST, optimize=True)
print("saved", DST, "size:", out.size, "bbox:", bbox)
