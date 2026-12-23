"""Build a landscape PDF offline from reviewed, redacted PNG evidence."""
import argparse
import io
import os
import re
from datetime import datetime
from pathlib import Path

from PIL import Image
from pypdf import PdfReader
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

W, H = landscape(A4)
GS = ("国家企业信用信息公示系统", "https://www.gsxt.gov.cn/")
CG = ("政府采购严重违法失信行为记录名单_中国政府采购网", "https://www.ccgp.gov.cn/cr/list")
ZX = ("全国法院失信被执行人名单信息公布与查询", "https://zxgk.court.gov.cn/shixin/")
TAX = ("重大税收违法失信主体_信用中国", "https://www.creditchina.gov.cn/zhuanxiangchaxun/zhongdashuishouweifaanjian/")
COURT = ("文书列表_中国裁判文书网", "https://wenshu.court.gov.cn/")
# Item, bookmark, source, maximum width, top offset, image names and gaps (pt).
PLAN = [
    (5, "企业基本信息", GS, 790, 32, ["registry_header",4,"entity",4,"registration"]),
    (5, "经营范围、营业期限、发起人及主要人员", GS, 700, 31, ["business_scope","officers"]),
    (5, "年度报告 · 股东及出资信息", GS, 628, 32, ["annual_header","shareholders"]),
    (6, "经营异常名录信息", GS, 790, 32, ["registry_header",7,"entity",8,"abnormal"]),
    (7, "严重违法失信名单信息", GS, 790, 32, ["registry_header",7,"entity",8,"blacklist"]),
    (8, "政府采购严重违法失信行为记录名单 · 企业名称", CG, 784, 58, ["procurement_name"]),
    (8, "政府采购严重违法失信行为记录名单 · 信用代码", CG, 784, 58, ["procurement_code"]),
    (9, "失信被执行人 · 企业", ZX, 756, 42, ["court_header",15,"debtor_company",15,"court_footer"]),
    (9, "失信被执行人 · 法定代表人", ZX, 756, 42, ["court_header",15,"debtor_person",15,"court_footer"]),
    (10, "重大税收违法失信主体", TAX, 674, 35, ["tax"]),
    (11, "单位行贿罪 · 企业", COURT, 786, 42, ["bribery_company"]),
    (12, "行贿罪 · 法定代表人", COURT, 786, 42, ["bribery_person"]),
]


def font_path(args):
    if args.font:
        return args.font, args.index
    paths = [("/System/Library/Fonts/STHeiti Light.ttc",1),
             (str(Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts"/"msyh.ttc"),0),
             ("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",0)]
    for path, index in paths:
        if Path(path).is_file():
            return path, index
    raise ValueError("请用 --font 指定支持简体中文的 TrueType 字体，必要时加 --index")


def prepare(folder):
    files = {p.stem:p for p in folder.glob("*.png") if p.is_file()}
    needed = {part for row in PLAN for part in row[-1] if isinstance(part, str)}
    missing = needed - files.keys()
    if missing:
        raise ValueError("缺少截图 " + ", ".join(sorted(missing)))
    unused = files.keys() - needed
    if unused:
        raise ValueError("发现未编排的 PNG，请核实有无漏页 " + str(len(unused)))
    pictures = {}
    for key in sorted(needed):
        with Image.open(files[key]) as img:
            if img.format != "PNG" or getattr(img, "n_frames", 1) != 1:
                raise ValueError("仅支持单帧 PNG " + key)
            if "A" in img.getbands() or "transparency" in img.info:
                img = img.convert("RGBA")
                rgb = Image.new("RGB", img.size, "white")
                rgb.paste(img, mask=img.getchannel("A"))
            else:
                rgb = img.convert("RGB")
            rgb.info.clear()
            pictures[key] = ImageReader(rgb)
    for left, right in [("debtor_company","debtor_person"),("bribery_person","bribery_company"),
                        ("procurement_name","procurement_code"),("blacklist","abnormal")]:
        if left in pictures and right in pictures and pictures[left].getRGBData() == pictures[right].getRGBData():
            raise ValueError("疑似重复使用结果截图 " + left + " / " + right)
    return pictures


def draw(pdf, number, row, pictures, stamp):
    item, label, (title, url), limit, top, parts = row
    bookmark = "p%d" % number
    pdf.bookmarkPage(bookmark)
    pdf.addOutlineEntry("第 %s 项　%s" % (item, label), bookmark)
    pdf.setFillGray(.1)
    pdf.setFont("Helvetica", 8.6)
    pdf.drawString(23, H-19, stamp)
    pdf.setFont("C", 9.2)
    pdf.drawCentredString(W/2, H-19, title)
    pdf.drawRightString(W-23, H-19, "第 %s 项" % item)
    pdf.setFont("Helvetica", 8.5)
    pdf.drawString(23, 17, url)
    pdf.linkURL(url, (22,14,24+pdfmetrics.stringWidth(url,"Helvetica",8.5),27))
    pdf.drawRightString(W-23, 17, "%d/%d" % (number, len(PLAN)))
    ratios = {}
    for name in parts:
        if isinstance(name, str):
            w,h = pictures[name].getSize()
            ratios[name] = h/w
    gaps = sum(v for v in parts if not isinstance(v, str))
    width = min(limit, (H-29-top-gaps)/sum(ratios[n] for n in parts if isinstance(n,str)))
    if width <= 0 or width > W-40:
        raise ValueError("检查布局 " + str(number))
    if width < limit*.85:
        print("复核缩小后的可读性，必要时拆页", number)
    y = top
    for name in parts:
        if isinstance(name, str):
            height = ratios[name]*width
            y += height
            pdf.drawImage(pictures[name], (W-width)/2, H-y, width, height)
        else:
            y += name
    pdf.showPage()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--font")
    parser.add_argument("--index", type=int, default=0)
    args = parser.parse_args()
    if args.output.suffix.lower() != ".pdf" or args.output.exists():
        parser.error("请指定一个未被占用的 PDF 文件名")
    pictures = prepare(args.folder)
    path, index = font_path(args)
    font = TTFont("C", path, subfontIndex=index)
    labels = "".join(str(row[:3]) for row in PLAN) + "第项"
    if any(not font.face.charToGlyph.get(ord(ch)) for ch in labels if '\u4e00' <= ch <= '\u9fff'):
        raise ValueError("字体缺少中文字符，请更换 --font")
    pdfmetrics.registerFont(font)
    stream = io.BytesIO()
    pdf = Canvas(stream, pagesize=(W,H), pageCompression=1)
    pdf.setTitle("企业信用查询材料")
    pdf.setAuthor("查询材料汇编")
    stamp = datetime.now().strftime("%Y/%m/%d %H:%M")
    for n, row in enumerate(PLAN, 1):
        draw(pdf, n, row, pictures, stamp)
    pdf.save()
    doc = PdfReader(stream)
    if len(doc.pages) != len(PLAN) or len(doc.outline) != len(PLAN):
        raise ValueError("页数或书签异常")
    for n, page in enumerate(doc.pages, 1):
        text = page.extract_text()
        if not page.images or f"{n}/{len(PLAN)}" not in text or re.search(r"\d{17}[0-9Xx]",text):
            raise ValueError("复核页码、截图或敏感文字 " + str(n))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as target:
        target.write(stream.getvalue())
    print(len(PLAN), "页已生成。仍需逐页目视核对主体、结果、脱敏和打印范围。")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as err:
        raise SystemExit(str(err)) from None
