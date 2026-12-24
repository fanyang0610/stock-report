"""The Chinese names a report shows for what its sources name in English: Nasdaq's industries and the SEC's forms and 8-K items."""


from stockreport.fetch import sec

INDUSTRY = {
    "Medicinal Chemicals and Botanical Products": "原料药和植物药", "Accident &Health Insurance": "意外和健康保险", "Advertising": "广告", "Aerospace": "航空航天",
    "Agricultural Chemicals": "农用化学品", "Air Freight/Delivery Services": "航空货运和快递", "Apparel": "服装", "Auto & Home Supply Stores": "汽车和家居用品零售",
    "Auto Manufacturing": "汽车制造", "Auto Parts:O.E.M.": "汽车零部件", "Automotive Aftermarket": "汽车售后", "Beverages (Production/Distribution)": "饮料",
    "Biotechnology: Biological Products (No Diagnostic Substances)": "生物制品", "Biotechnology: Commercial Physical & Biological Resarch": "研发外包服务",
    "Biotechnology: Electromedical & Electrotherapeutic Apparatus": "电子医疗设备", "Biotechnology: In Vitro & In Vivo Diagnostic Substances": "诊断试剂",
    "Biotechnology: Laboratory Analytical Instruments": "实验室分析仪器", "Biotechnology: Pharmaceutical Preparations": "制药", "Broadcasting": "广播电视",
    "Building Materials": "建筑材料", "Building operators": "物业运营", "Business Services": "商业服务", "Cable & Other Pay Television Services": "有线和付费电视",
    "Catalog/Specialty Distribution": "电商和专业分销", "Clothing/Shoe/Accessory Stores": "服饰零售", "Coal Mining": "煤炭", "Commercial Banks": "商业银行",
    "Computer Communications Equipment": "网络设备", "Computer Manufacturing": "计算机制造", "Computer Software: Prepackaged Software": "软件",
    "Computer Software: Programming Data Processing": "互联网和数据服务", "Computer peripheral equipment": "计算机外设", "Construction/Ag Equipment/Trucks": "工程和农业机械、卡车",
    "Consumer Electronics/Appliances": "消费电子和家电", "Consumer Electronics/Video Chains": "消费电子零售", "Containers/Packaging": "纸品和包装",
    "Department/Specialty Retail Stores": "百货和专业零售", "Diversified Commercial Services": "综合商业服务", "Diversified Financial Services": "综合金融服务",
    "EDP Services": "信息技术服务", "Electric Utilities: Central": "电力", "Electrical Products": "电气设备", "Electronic Components": "电子元件",
    "Engineering & Construction": "工程建设", "Environmental Services": "环保服务", "Farming/Seeds/Milling": "农业和粮食加工", "Finance: Consumer Services": "消费金融和支付",
    "Fluid Controls": "流体控制设备", "Food Chains": "食品超市", "Food Distributors": "食品分销", "Garments and Clothing": "服装", "Home Furnishings": "家居用品",
    "Homebuilding": "住宅建筑", "Hospital/Nursing Management": "医院和护理", "Hotels/Resorts": "酒店和度假村", "Industrial Machinery/Components": "工业机械和部件",
    "Industrial Specialties": "工业专用品", "Integrated Freight & Logistics": "综合物流", "Integrated oil Companies": "综合石油", "Investment Bankers/Brokers/Service": "投资银行和券商",
    "Investment Managers": "资产管理", "Life Insurance": "人寿保险", "Major Banks": "大型银行", "Major Chemicals": "大型化工", "Marine Transportation": "海运",
    "Meat/Poultry/Fish": "肉类和水产", "Medical Electronics": "医疗电子", "Medical Specialities": "医疗专用品", "Medical/Dental Instruments": "医疗器械",
    "Medical/Nursing Services": "医疗服务", "Metal Fabrications": "金属制品", "Metal Mining": "金属矿业", "Military/Government/Technical": "军工和政府技术服务",
    "Mining & Quarrying of Nonmetallic Minerals (No Fuels)": "非金属矿业", "Misc Corporate Leasing Services": "租赁服务", "Miscellaneous": "综合",
    "Miscellaneous manufacturing industries": "其他制造", "Natural Gas Distribution": "天然气分销", "Newspapers/Magazines": "报刊", "Office Equipment/Supplies/Services": "办公设备和服务",
    "Oil & Gas Production": "油气开采", "Oil and Gas Field Machinery": "油田设备", "Oil/Gas Transmission": "油气管道", "Oilfield Services/Equipment": "油田服务",
    "Ophthalmic Goods": "眼科用品", "Ordnance And Accessories": "武器和配件", "Other Consumer Services": "其他消费服务", "Other Metals and Minerals": "其他金属和矿物",
    "Other Pharmaceuticals": "其他制药", "Other Specialty Stores": "其他专业零售", "Package Goods/Cosmetics": "日化用品", "Packaged Foods": "包装食品",
    "Paints/Coatings": "涂料", "Paper": "造纸", "Plastic Products": "塑料制品", "Pollution Control Equipment": "环保设备", "Power Generation": "发电", "Precious Metals": "贵金属",
    "Precision Instruments": "精密仪器", "Professional Services": "专业服务", "Property-Casualty Insurers": "财产保险", "Publishing": "出版", "RETAIL: Building Materials": "建材零售",
    "Radio And Television Broadcasting And Communications Equipment": "广播和通信设备", "Railroads": "铁路", "Real Estate": "房地产", "Real Estate Investment Trusts": "房地产信托",
    "Recreational Games/Products/Toys": "游戏和玩具", "Restaurants": "餐饮", "Retail-Auto Dealers and Gas Stations": "汽车经销和加油站", "Retail-Drug Stores and Proprietary Stores": "药店",
    "Retail: Computer Software & Peripheral Equipment": "软件和外设零售", "Savings Institutions": "储蓄银行", "Semiconductors": "半导体", "Services-Misc. Amusement & Recreation": "娱乐休闲",
    "Shoe Manufacturing": "制鞋", "Specialty Chemicals": "特种化工", "Specialty Foods": "特色食品", "Specialty Insurers": "专业保险", "Steel/Iron Ore": "钢铁和铁矿石",
    "Telecommunications Equipment": "通信服务和设备", "Transportation Services": "运输服务", "Trucking Freight/Courier Services": "卡车货运和快递",
    "Water Sewer Pipeline Comm & Power Line Construction": "管线和电网建设", "Water Supply": "供水"}
SECTOR = {"Technology": "科技", "Healthcare": "医疗保健", "Financial Services": "金融服务", "Consumer Cyclical": "可选消费", "Consumer Defensive": "日常消费",
          "Industrials": "工业", "Energy": "能源", "Basic Materials": "基础材料", "Communication Services": "通信服务", "Utilities": "公用事业", "Real Estate": "房地产"}
FORMS = {"10-Q": "季度报告", "10-K": "年度报告", "20-F": "年度报告", "40-F": "年度报告", "6-K": "境外公司临时报告", "NT 10-Q": "季报延迟提交通知", "NT 10-K": "年报延迟提交通知",
         "SC TO-T": "第三方要约收购", "SC TO-I": "公司要约回购", "SC 14D9": "董事会对要约的回应", "PREM14A": "并购投票文件（初稿）", "DEFM14A": "并购投票文件", "S-4": "并购或换股登记",
         "425": "并购沟通文件", "15-12B": "注销登记", "25-NSE": "退市通知"} | dict.fromkeys(("SC 13D", "SCHEDULE 13D"), "持股 5% 以上并有意影响公司的股东申报") | dict.fromkeys(
             ("SC 13D/A", "SCHEDULE 13D/A"), "持股 5% 以上股东的申报更新")
ITEMS = {"1.01": "签订重大协议", "1.02": "终止重大协议", "1.03": "破产或接管", "1.05": "重大网络安全事件", "2.01": "完成收购或出售资产", "2.02": "业绩公告", "2.03": "新增重大债务",
         "2.04": "债务提前到期", "2.05": "重组或关停费用", "2.06": "重大减值", "3.01": "退市或不符合上市规则的通知", "3.02": "非公开发行股份", "3.03": "股东权利变更", "4.01": "更换审计师",
         "4.02": "此前的财务报表不再可靠", "5.01": "控制权变更", "5.02": "董事或高管变动", "5.03": "公司章程修改", "5.07": "股东投票结果"}
SAID = {sec.ITEMS[k]: v for k, v in ITEMS.items()}


STORED = {"street": "分析师预测和目标价", "consensus": "分析师预测和目标价", "statements": "财务报表", "latest": "财务报表", "trailing": "财务报表", "quarters": "财务报表",
          "second": "财务报表的第二来源", "segments": "分部收入", "daily": "股价", "monthly": "股价", "tencent": "股价", "dividends": "股息和拆股", "splits": "股息和拆股",
          "bonus": "股息和拆股", "filings": "公告", "headlines": "新闻标题", "sections": "年报原文", "flows": "资金流向", "regulated": "监管指标"}


def industry(name: str | None, sector: str | None = None) -> str | None:
    """`sector`: Yahoo's, said for a company outside the lists, whose industry only Yahoo names (in English)."""
    if not name or name.strip() in INDUSTRY:
        return INDUSTRY[name.strip()] if name else name
    return SECTOR.get(sector, name) if name.isascii() else name.rstrip(" ⅡⅢI")  # 申万's level mark (白酒Ⅱ) is no part of the name


def as_of(files: dict[str, str]) -> list[tuple[str, list[str]]]:
    """When each kind of data was fetched, the newest day first: [(day, [kind, ...])]."""
    days = {}
    for file, day in files.items():
        if (kind := STORED.get(file.split(".")[0])) and day > days.get(kind, ""):
            days[kind] = day
    return [(day, [k for k, d in days.items() if d == day]) for day in sorted(set(days.values()), reverse=True)]


def filing(title: str) -> str:
    """A US filing's title in Chinese (8-K: Results of operations; Item 9.01 -> 8-K 业绩公告); any other stays as it is."""
    form, sep, said = title.partition(": ")
    base = form.removesuffix("/A")
    if not sep or base != "8-K" and form not in FORMS and base not in FORMS:
        return title
    if base != "8-K":
        return f"{form} {FORMS.get(form) or FORMS[base]}"
    parts = [SAID[x] for x in said.split("; ") if x in SAID]
    return f"{form} {'、'.join(parts) or '其他事项'}"

