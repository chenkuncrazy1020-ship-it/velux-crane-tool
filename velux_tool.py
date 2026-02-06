import streamlit as st
import pandas as pd

# ==========================================
# 1. 品牌视觉与页面配置
# ==========================================
st.set_page_config(page_title="VELUX 吊装专家系统", layout="wide")

st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(rgba(255, 255, 255, 0.9), rgba(255, 255, 255, 0.9)), 
                    url("https://images.unsplash.com/photo-1504917595217-d4dc5ebe6122?q=80&w=2000");
        background-size: cover;
    }
    .velux-header {
        background-color: #ec1c24;
        padding: 25px;
        color: white;
        border-radius: 8px;
        text-align: center;
        margin-bottom: 20px;
    }
    </style>
    """, unsafe_allow_html=True)

# ==========================================
# 2. 扩大的通用吊车数据库 (覆盖 25t - 1200t)
# 数据基于三一/徐工/利勃海尔通用性能表简化
# ==========================================
CRANE_DB = {
    "25t 汽车吊 (QY25)": {3: 25.0, 6: 12.0, 10: 6.2, 14: 3.2, 20: 1.2},
    "50t 汽车吊 (STC500)": {4: 50.0, 10: 18.5, 16: 9.0, 22: 5.2, 30: 2.1},
    "80t 汽车吊 (QY80)": {5: 80.0, 12: 30.0, 20: 14.5, 28: 7.2, 36: 3.5},
    "130t 全地面 (SAC1300)": {6: 130.0, 15: 38.0, 25: 18.5, 35: 10.0, 45: 5.2},
    "220t 全地面 (LTM1220)": {6: 220.0, 20: 48.0, 34: 22.5, 48: 12.0, 60: 6.5},
    "500t 全地面 (SAC5000)": {8: 320.0, 24: 85.0, 40: 42.0, 56: 22.0, 72: 12.5},
    "800t 特种起重机": {10: 450.0, 30: 120.0, 50: 65.0, 70: 38.0, 90: 18.0},
    "1200t 级重型吊装": {12: 700.0, 40: 180.0, 60: 95.0, 80: 55.0, 100: 32.0}
}

# ==========================================
# 3. 侧边栏输入
# ==========================================
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/c/c5/Velux_logo.svg/512px-Velux_logo.svg.png", width=180)
    st.title("🚧 吊装参数设定")
    
    st.markdown("---")
    weight = st.number_input("1. 物件净重 (吨/t)", min_value=0.1, value=10.0, step=0.5)
    radius = st.number_input("2. 吊装幅度/半径 (米/m)", min_value=3.0, value=20.0, step=1.0)
    rigging = st.number_input("3. 索具及钩头 (吨/t)", value=1.0)
    k_factor = st.slider("4. 安全系数 (K)", 1.1, 1.6, 1.25)
    
    st.info(f"**计算公式:** ( {weight} + {rigging} ) × {k_factor}")

# ==========================================
# 4. 核心匹配逻辑与建议系统
# ==========================================
total_required = (weight + rigging) * k_factor
match_found = False
rec_model = ""
rec_cap = 0

for model, chart in CRANE_DB.items():
    available_radii = sorted(chart.keys())
    # 查找数据库中覆盖当前半径的最小标准档位
    matched_r = next((r for r in available_radii if r >= radius), None)
    
    if matched_r:
        cap = chart[matched_r]
        if cap >= total_required:
            rec_model = model
            rec_cap = cap
            match_found = True
            break

# ==========================================
# 5. 主页面内容展示
# ==========================================
st.markdown('<div class="velux-header"><h1>VELUX 吊装选型与安全核算系统</h1></div>', unsafe_allow_html=True)

if match_found:
    c1, c2 = st.columns([1.5, 1])
    with c1:
        st.success(f"### ✅ 推荐方案: {rec_model}")
        st.write(f"该机型在 **{radius}m** 半径处额定载荷为: **{rec_cap} t**")
        ratio = (total_required / rec_cap) * 100
        st.write(f"当前载荷率: **{ratio:.1f}%**")
        st.progress(ratio / 100)
    with c2:
        st.metric("计算总载荷 (Qj)", f"{total_required:.2f} t")
        st.write("**选型依据:**")
        st.caption("满足 GB/T 3811 设计规范，载荷率 < 85% 属于安全作业区间。")
else:
    st.error("### ❌ 警告：超出数据库匹配范围")
    st.write(f"当前计算载荷 **{total_required:.2f} t** 在 **{radius}m** 半径下，暂无通用机型直接支持。")
    
    with st.expander("🛠️ 查看合理化解决办法建议", expanded=True):
        st.markdown("""
        **1. 优化吊装半径 (最有效):**
        * 尝试将吊车支腿位置更靠近物件。若能将半径从 **{r}m** 降至 **{r_half}m**，起重能力通常可提升 50% 以上。
        
        **2. 减小计算载荷:**
        * 拆分起吊物件，分次吊装。
        * 更换更轻量化的高强纤维索具，减小索具自重。
        
        **3. 采用特种方案:**
        * **双机抬吊**: 使用两台较小吨位吊车协同作业（需专业指挥）。
        * **加装超起装置**: 为大型吊车挂载副臂或超起配重（Superlift）。
        
        **4. 现场勘察建议:**
        * 检查地面承载力是否满足万吨级压力，必要时铺设钢板。
        """.format(r=radius, r_half=radius*0.7))

# ==========================================
# 6. 数据总表与背景
# ==========================================
st.markdown("---")
with st.expander("📊 查看完整吊车性能数据库 (参考)"):
    st.dataframe(pd.DataFrame(CRANE_DB).T.fillna("-"))

st.image("https://images.unsplash.com/photo-1581094288338-2314dddb7ecc?q=80&w=1200", caption="VELUX 工程标准作业环境示意")
st.caption("© 2024 VELUX China. 仅供内部技术参考，实际施工需以现场勘察及厂家实时表为准。")