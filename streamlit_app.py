import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

# 设置页面配置
st.set_page_config(page_title="教培机构薪资与利润动态模型", layout="wide")

# ---------------------- 左侧参数面板 ----------------------
st.sidebar.title("📊 核心参数调整")

# 1. 学员与排课参数
st.sidebar.subheader("1. 学员与排课")
elementary_students = st.sidebar.slider("小学学员数", 50, 300, 200, 10)
middle_students = st.sidebar.slider("初中学员数", 30, 150, 100, 10)
monthly_classes_per_class = st.sidebar.slider("每月排课节数/班", 2, 8, 4, 1)
avg_class_size_elementary = st.sidebar.slider("小学平均班额", 10, 28, 25, 1)
avg_class_size_middle = st.sidebar.slider("初中平均班额", 10, 28, 20, 1)

# 2. 教学质量参数
st.sidebar.subheader("2. 教学质量")
full_class_rate = st.sidebar.slider("满班率", 0.5, 1.0, 0.9, 0.01)
attendance_rate = st.sidebar.slider("出勤率", 0.7, 1.0, 0.95, 0.01)
renewal_rate = st.sidebar.slider("续班率", 0.6, 1.2, 0.9, 0.01)
refund_classes = st.sidebar.number_input("月度退课总节数", 0, 50, 5, 1)

# 3. 校区老师配置
st.sidebar.subheader("3. 校区老师配置")
teacher_a_count = st.sidebar.number_input("A级老师人数", 0, 5, 2, 1)
teacher_a_classes = st.sidebar.number_input("A级老师人均月排课", 5, 20, 10, 1)
teacher_b_count = st.sidebar.number_input("B级老师人数", 0, 5, 3, 1)
teacher_b_classes = st.sidebar.number_input("B级老师人均月排课", 5, 20, 12, 1)
teacher_c_count = st.sidebar.number_input("C级老师人数", 0, 5, 3, 1)
teacher_c_classes = st.sidebar.number_input("C级老师人均月排课", 5, 20, 14, 1)
teacher_d_count = st.sidebar.number_input("D级老师人数", 0, 3, 1, 1)
teacher_d_classes = st.sidebar.number_input("D级老师人均月排课", 5, 20, 16, 1)
teacher_e_count = st.sidebar.number_input("E级老师人数", 0, 3, 1, 1)
teacher_e_classes = st.sidebar.number_input("E级老师人均月排课", 5, 20, 18, 1)

# 4. 特约老师配置
st.sidebar.subheader("4. 特约老师配置")
special_teacher_hourly_fee = st.sidebar.number_input("特约老师课时费（元/节）", 100, 500, 200, 10)
special_teacher_classes = st.sidebar.number_input("特约老师月排课节数", 0, 50, 10, 1)

# 5. 销售配置
st.sidebar.subheader("5. 销售配置")
sales_count = st.sidebar.number_input("销售人数", 1, 3, 2, 1)
sales_leads = st.sidebar.number_input("月度线索量", 0, 200, 120, 10)
sales_visits = st.sidebar.number_input("月度到店量", 0, 50, 25, 5)
sales_new_students = st.sidebar.number_input("月度新学员数", 0, 50, 20, 1)
sales_base_salary = st.sidebar.number_input("销售底薪（元/月）", 3000, 5000, 4000, 100)
sales_commission_rate = st.sidebar.slider("销售提成比例", 0.03, 0.1, 0.06, 0.01)

# 6. 校长配置
st.sidebar.subheader("6. 校长配置")
principal_base_salary = st.sidebar.number_input("校长底薪（元/月）", 8000, 15000, 10000, 500)
principal_commission_rate = st.sidebar.slider("校长营收提成比例", 0.01, 0.05, 0.02, 0.005)
principal_performance_rate = st.sidebar.slider("校长业绩完成率", 0.5, 1.2, 1.0, 0.05)

# 7. 老板配置
st.sidebar.subheader("7. 老板配置")
boss_is_principal = st.sidebar.checkbox("老板自己当校长", value=True)
dividend_ratio = st.sidebar.slider("分红比例（税后净利润）", 0.5, 0.9, 0.8, 0.05)

# ---------------------- 核心计算逻辑 ----------------------
def calculate_all():
    # 1. 机构收入
    elementary_income = elementary_students * 200 * monthly_classes_per_class
    middle_income = middle_students * 210 * monthly_classes_per_class
    special_teacher_income = special_teacher_hourly_fee * special_teacher_classes * 0.5
    total_revenue = elementary_income + middle_income + special_teacher_income

    # 2. 固定成本
    rent = 20000
    equipment_amortization = 120000 / 36
    decoration_amortization = 200000 / 36
    fixed_cost = rent + equipment_amortization + decoration_amortization

    # 3. 校区老师薪资
    teacher_levels = {
        'A': {'base': 2000, 'social': 0, 'hourly': 120, 'count': teacher_a_count, 'classes': teacher_a_classes},
        'B': {'base': 3000, 'social': 1145.97, 'hourly': 140, 'count': teacher_b_count, 'classes': teacher_b_classes},
        'C': {'base': 4000, 'social': 1145.97, 'hourly': 160, 'count': teacher_c_count, 'classes': teacher_c_classes},
        'D': {'base': 5000, 'social': 1145.97, 'hourly': 180, 'count': teacher_d_count, 'classes': teacher_d_classes},
        'E': {'base': 6000, 'social': 1145.97, 'hourly': 200, 'count': teacher_e_count, 'classes': teacher_e_classes},
    }

    total_teacher_salary = 0
    total_teacher_social = 0
    teacher_salary_details = []
    total_teacher_count = teacher_a_count + teacher_b_count + teacher_c_count + teacher_d_count + teacher_e_count

    for level, data in teacher_levels.items():
        if data['count'] == 0:
            continue
        # 单个老师薪资
        base = data['base']
        social = data['social']
        hourly_fee = data['hourly']
        classes = data['classes']
        # 课时费
        class_fee = hourly_fee * classes * full_class_rate * attendance_rate
        # 续班奖金（季度均摊到月）
        renewal_students = int((data['count'] * avg_class_size_elementary) * renewal_rate)
        if renewal_rate < 0.8:
            renewal_bonus = 0
        elif renewal_rate < 0.85:
            renewal_bonus = 30 * renewal_students / 3
        elif renewal_rate < 0.9:
            renewal_bonus = 50 * renewal_students / 3
        elif renewal_rate < 1.0:
            renewal_bonus = 70 * renewal_students / 3
        elif renewal_rate == 1.0:
            renewal_bonus = 90 * renewal_students / 3
        else:
            renewal_bonus = 100 * renewal_students / 3
        # 退课扣款
        refund_deduction = (refund_classes / total_teacher_count) * hourly_fee * 1.5 if total_teacher_count > 0 else 0
        # 单个老师总薪资
        single_salary = base + class_fee + renewal_bonus - refund_deduction
        # 该级别所有老师总薪资
        level_total_salary = single_salary * data['count']
        level_total_social = social * data['count']
        total_teacher_salary += level_total_salary
        total_teacher_social += level_total_social
        teacher_salary_details.append({'级别': level, '人数': data['count'], '总薪资': level_total_salary})

    # 4. 特约老师薪资
    special_teacher_salary = special_teacher_hourly_fee * special_teacher_classes * 0.5

    # 5. 销售人员薪资
    sales_base_total = sales_base_salary * sales_count
    sales_social_total = 1145.97 * sales_count
    # 新学员首笔学费（小学3200元/学期，初中3360元/学期，按4个月均摊）
    new_student_fee_elementary = 3200 / 4
    new_student_fee_middle = 3360 / 4
    # 新学员小学初中比例匹配现有学员
    total_students = elementary_students + middle_students
    new_elementary = int(sales_new_students * (elementary_students / total_students)) if total_students > 0 else 0
    new_middle = sales_new_students - new_elementary
    sales_commission = (new_elementary * new_student_fee_elementary + new_middle * new_student_fee_middle) * sales_commission_rate
    # 目标奖金
    sales_bonus = 0
    if sales_leads >= 100 and sales_visits >= 20:
        sales_bonus += 1000 * sales_count
    if sales_new_students >= 15:
        sales_bonus += 2000 * sales_count
    # 销售总薪资
    total_sales_salary = sales_base_total + sales_commission + sales_bonus
    total_sales_social = sales_social_total

    # 6. 校长薪资
    principal_base = principal_base_salary
    principal_social = 1145.97
    # 校长提成
    if principal_performance_rate >= 0.9:
        principal_commission = total_revenue * principal_commission_rate
    elif principal_performance_rate >= 0.8:
        principal_commission = total_revenue * principal_commission_rate * 0.75
    else:
        principal_commission = total_revenue * principal_commission_rate * 0.5
    # 校长总薪资
    total_principal_salary = principal_base + principal_commission
    total_principal_social = principal_social

    # 7. 公司承担社保合计
    total_company_social = total_teacher_social + total_sales_social + total_principal_social

    # 8. 税费
    # 增值税及附加
    vat = total_revenue / 1.01 * 0.01
    surtax = vat * 0.12
    total_tax_surtax = vat + surtax
    # 企业所得税
    total_personnel_cost = total_teacher_salary + special_teacher_salary + total_sales_salary + total_principal_salary + total_company_social
    accounting_profit = total_revenue / 1.01 - fixed_cost - total_personnel_cost - surtax
    corporate_tax = accounting_profit * 0.05 if accounting_profit > 0 else 0
    # 税后净利润
    net_profit = accounting_profit - corporate_tax

    # 9. 老板实际收入
    boss_salary = 0
    boss_salary_tax = 0
    if boss_is_principal:
        # 老板当校长的工资个税计算
        principal_taxable = total_principal_salary - principal_social - 5000
        if principal_taxable <= 0:
            boss_salary_tax = 0
        elif principal_taxable <= 3000:
            boss_salary_tax = principal_taxable * 0.03
        elif principal_taxable <= 12000:
            boss_salary_tax = principal_taxable * 0.1 - 210
        elif principal_taxable <= 25000:
            boss_salary_tax = principal_taxable * 0.2 - 1410
        else:
            boss_salary_tax = principal_taxable * 0.25 - 2660
        boss_salary = total_principal_salary - principal_social - boss_salary_tax

    # 分红计算
    dividend = net_profit * dividend_ratio if net_profit > 0 else 0
    dividend_tax = dividend * 0.2
    boss_dividend = dividend - dividend_tax

    # 老板总实际收入
    boss_total_income = boss_salary + boss_dividend

    return {
        'total_revenue': total_revenue,
        'fixed_cost': fixed_cost,
        'total_teacher_salary': total_teacher_salary,
        'special_teacher_salary': special_teacher_salary,
        'total_sales_salary': total_sales_salary,
        'total_principal_salary': total_principal_salary,
        'total_company_social': total_company_social,
        'total_tax_surtax': total_tax_surtax,
        'corporate_tax': corporate_tax,
        'net_profit': net_profit,
        'boss_total_income': boss_total_income,
        'boss_salary': boss_salary,
        'boss_dividend': boss_dividend,
        'teacher_salary_details': teacher_salary_details,
        'total_personnel_cost': total_personnel_cost
    }

# 执行计算
results = calculate_all()

# ---------------------- 前端可视化页面 ----------------------
st.title("🎯 教培机构薪资与利润动态模型")

# 1. 核心指标卡片
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("月度总营收", f"¥{results['total_revenue']:,.0f}")
with col2:
    st.metric("月度税后净利润", f"¥{results['net_profit']:,.0f}")
with col3:
    st.metric("老板月度实际到手", f"¥{results['boss_total_income']:,.0f}")
with col4:
    labor_ratio = results['total_personnel_cost'] / results['total_revenue'] * 100 if results['total_revenue'] > 0 else 0
    st.metric("人力成本占比", f"{labor_ratio:.1f}%")

# 2. 营收成本利润饼图
st.subheader("📈 机构营收、成本与利润构成")
pie_labels = ['固定成本', '校区老师薪资', '特约老师薪资', '销售薪资', '校长薪资', '公司社保', '税费', '税后净利润']
pie_values = [
    results['fixed_cost'],
    results['total_teacher_salary'],
    results['special_teacher_salary'],
    results['total_sales_salary'],
    results['total_principal_salary'],
    results['total_company_social'],
    results['total_tax_surtax'] + results['corporate_tax'],
    results['net_profit']
]
fig_pie = go.Figure(data=[go.Pie(labels=pie_labels, values=pie_values, hole=.3, textinfo='label+percent')])
fig_pie.update_layout(title_text="成本与利润占比", height=500)
st.plotly_chart(fig_pie, use_container_width=True)

# 3. 各岗位薪资对比柱状图
st.subheader("💼 各岗位薪资对比")
bar_labels = ['校区老师', '特约老师', '销售', '校长']
bar_values = [
    results['total_teacher_salary'],
    results['special_teacher_salary'],
    results['total_sales_salary'],
    results['total_principal_salary']
]
fig_bar = go.Figure(data=[go.Bar(
    x=bar_labels, 
    y=bar_values, 
    text=[f"¥{v:,.0f}" for v in bar_values], 
    textposition='auto'
)])
fig_bar.update_layout(title_text="各岗位月度薪资总额", height=400, yaxis_title="金额（元）")
st.plotly_chart(fig_bar, use_container_width=True)

# 4. 老板收入随学员数变化趋势
st.subheader("📊 老板收入随总学员数变化趋势")
student_range = range(100, 501, 20)
boss_income_trend = []
for s in student_range:
    temp_elementary = int(s * 0.67)
    temp_middle = s - temp_elementary
    temp_revenue = temp_elementary * 200 * monthly_classes_per_class + temp_middle * 210 * monthly_classes_per_class + special_teacher_hourly_fee * special_teacher_classes * 0.5
    temp_profit = temp_revenue / 1.01 - results['fixed_cost'] - results['total_personnel_cost'] - (temp_revenue / 1.01 * 0.01 * 1.12)
    temp_corporate_tax = temp_profit * 0.05 if temp_profit > 0 else 0
    temp_net_profit = temp_profit - temp_corporate_tax
    temp_dividend = temp_net_profit * dividend_ratio if temp_net_profit > 0 else 0
    temp_boss_income = results['boss_salary'] + (temp_dividend - temp_dividend * 0.2)
    boss_income_trend.append(temp_boss_income)

df_trend = pd.DataFrame({'总学员数': student_range, '老板月度实际收入': boss_income_trend})
fig_trend = px.line(df_trend, x='总学员数', y='老板月度实际收入', title='老板收入随总学员数变化趋势')
fig_trend.update_layout(xaxis_title='总学员数', yaxis_title='老板月度实际收入（元）', height=400)
st.plotly_chart(fig_trend, use_container_width=True)

# 5. 详细数据表格
st.subheader("📋 详细数据明细")
st.write("### 校区老师薪资明细")
df_teachers = pd.DataFrame(results['teacher_salary_details'])
df_teachers['总薪资'] = df_teachers['总薪资'].apply(lambda x: f"¥{x:,.0f}")
st.table(df_teachers)

st.write("### 核心财务数据汇总")
financial_data = {
    '项目': ['月度总营收', '固定成本', '校区老师薪资', '特约老师薪资', '销售薪资', '校长薪资', '公司承担社保', '增值税及附加', '企业所得税', '税后净利润', '老板工资到手', '老板分红到手', '老板总到手'],
    '金额（元）': [
        f"¥{results['total_revenue']:,.0f}",
        f"¥{results['fixed_cost']:,.0f}",
        f"¥{results['total_teacher_salary']:,.0f}",
        f"¥{results['special_teacher_salary']:,.0f}",
        f"¥{results['total_sales_salary']:,.0f}",
        f"¥{results['total_principal_salary']:,.0f}",
        f"¥{results['total_company_social']:,.0f}",
        f"¥{results['total_tax_surtax']:,.0f}",
        f"¥{results['corporate_tax']:,.0f}",
        f"¥{results['net_profit']:,.0f}",
        f"¥{results['boss_salary']:,.0f}",
        f"¥{results['boss_dividend']:,.0f}",
        f"¥{results['boss_total_income']:,.0f}"
    ]
}
df_financial = pd.DataFrame(financial_data)
st.table(df_financial)
